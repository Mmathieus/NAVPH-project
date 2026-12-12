using System;
using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Cracks every block Hold finds not holding, collapses them, pours loose rubble and breaks loose supports</summary>
    public class Ceiling : MonoBehaviour
    {
        // Time of what has not happened, a block that does not crack has it as its crack start
        private const float Never = float.PositiveInfinity;
        // The eight cells that share a side or a corner with a cell, cracking blocks touching like this fall together
        private static readonly Vector2Int[] Neighbors =
        {
            Vector2Int.up, Vector2Int.down, Vector2Int.left, Vector2Int.right,
            new Vector2Int(-1, 1), new Vector2Int(1, 1), new Vector2Int(-1, -1), new Vector2Int(1, -1),
        };
        // Outside the world -> no block counts as dug, the hold of the world as it is
        private static readonly Vector2Int NoCell = new Vector2Int(-1, -1);

        [SerializeField] private World _world;
        [Tooltip("Rubble stops on the body and falls with its acceleration and top speed, only a collapse onto it hurts")]
        [SerializeField] private MinerMovement _movement;
        [SerializeField] private Health _health;
        [Tooltip("Hangs like any block but never cracks, the buildings stand on it")]
        [SerializeField] private BlockType _foundation;
        [Tooltip("The shortest warning counts from the stability of soil")]
        [SerializeField] private BlockType _soil;
        [Tooltip("Seconds a cracking group of soil cannot fall, GDD chapter 4")]
        [SerializeField] private float _shortestWarningInSoil = 5f;
        [Tooltip("Seconds the shortest warning is shorter for each point of stability above soil, GDD chapter 4")]
        [SerializeField] private float _warningCutPerStability = 1f;
        [Tooltip("Chance a cracking block falls each second after the shortest warning, GDD chapter 4")]
        [SerializeField] private float _collapseChancePerBlock = 0.1f;
        [Tooltip("Points of health rubble takes when it falls on the miner, GDD chapter 4")]
        [SerializeField] private int _collapseDamage = 40;

        private readonly List<CrackingGroup> _crackingGroups = new List<CrackingGroup>();
        // The lowest piece of each loose pile, rubble with an empty cell under it
        private readonly List<Vector2Int> _looseRubble = new List<Vector2Int>();
        // The bottom cell of each support with an empty cell under it
        private readonly List<Vector2Int> _looseSupports = new List<Vector2Int>();
        // The lowest piece of each column a collapse dropped onto the miner, by the cell it lands in, it hurts once it lands
        private readonly Dictionary<Vector2Int, FallingPiece> _piecesOverMiner = new Dictionary<Vector2Int, FallingPiece>();
        // Cells of those that landed in this frame, kept for every frame
        private readonly List<Vector2Int> _landed = new List<Vector2Int>();
        // Every foundation block, it is never dug and never falls -> found once
        private readonly List<Vector2Int> _foundationCells = new List<Vector2Int>();
        // The hold for cracking: a support always carries the ceiling above it
        private Hold _hold;
        // The strict hold for the foundation check: a support carries only while the block under it holds
        private Hold _strictHold;
        // The strict hold as if the block the miner digs were gone -> the dig is refused before it takes the hold
        private Hold _strictHoldAfterDig;
        // Indexed [x, y] as in World, when the group of the block started to crack, Never when it does not crack
        private float[,] _crackStartTimes;
        // Indexed the same, the stage the group of the block was last at: 0 no crack, 1 cracks, 2 can fall
        private int[,] _crackStages;
        // Indexed the same, the block is in a group already while the groups are found
        private bool[,] _isGrouped;
        // The soonest end of a warning still to come, then the cracks of that group grow
        private float _nextFallTime = Never;
        // A change of the world only marks the hold outdated, it is worked out once when something reads it
        private bool _isHoldOutdated;
        private bool _isStrictHoldOutdated;
        // The cell of the last foundation check and its answer, NoCell after a change of the world
        private Vector2Int _checkedCell = NoCell;
        private bool _holdsWithoutCheckedCell;

        public IReadOnlyList<CrackingGroup> CrackingGroups => _crackingGroups;
        public int CollapseDamage => _collapseDamage;
        public event Action CracksChanged;
        /// <summary>The group started to crack, or its warning ended and it can fall</summary>
        public event Action<CrackingGroup> CrackStarted;
        /// <summary>The group that collapsed, its cells hold rubble now</summary>
        public event Action<CrackingGroup> CeilingCollapsed;
        /// <summary>One column of a collapse or a pour, its cells hold the rubble now</summary>
        public event Action<RubbleFall> RubbleFell;

        private void OnEnable()
        {
            _world.Filled += OnFilled;
            _world.CellChanged += OnCellChanged;
        }

        private void Update()
        {
            // Each step can change the world -> the next one reads the hold worked out again
            RefreshHold();
            PourLooseRubble();
            RefreshHold();
            BreakLooseSupports();
            RefreshHold();
            // Before the collapses -> a new piece starts in the next frame and never lands sooner than RubbleFallView shows it
            LandOnMiner();
            // The second stage comes with time, not with a change of the world
            if (Time.time >= _nextFallTime)
            {
                _nextFallTime = NextFallTime();
                CracksChanged?.Invoke();
                AnnounceCracks();
            }
            foreach (CrackingGroup group in _crackingGroups)
            {
                if (RollsToFall(group))
                {
                    Collapse(group);
                }
            }
        }

        // Changes from the whole frame are worked out before it is drawn -> cracks appear in the frame of the change
        private void LateUpdate()
        {
            RefreshHold();
        }

        private void OnDisable()
        {
            _world.Filled -= OnFilled;
            _world.CellChanged -= OnCellChanged;
        }

        /// <summary>Whether every foundation block that holds now still holds without the block in the cell, by the strict hold</summary>
        public bool HoldsFoundationWithout(Vector2Int cell)
        {
            // MinerDigging asks in every frame of a dig -> the answer stays until the target or the world changes
            if (cell != _checkedCell)
            {
                _checkedCell = cell;
                _holdsWithoutCheckedCell = CheckFoundationWithout(cell);
            }
            return _holdsWithoutCheckedCell;
        }

        private void OnFilled()
        {
            _hold = new Hold(_world, isStrict: false);
            _strictHold = new Hold(_world, isStrict: true);
            _strictHoldAfterDig = new Hold(_world, isStrict: true);
            _crackStartTimes = new float[_world.Width, _world.Height];
            _crackStages = new int[_world.Width, _world.Height];
            _isGrouped = new bool[_world.Width, _world.Height];
            for (int x = 0; x < _world.Width; x++)
            {
                for (int y = 0; y < _world.Height; y++)
                {
                    _crackStartTimes[x, y] = Never;
                    var cell = new Vector2Int(x, y);
                    if (_world.GetBlock(cell) == _foundation)
                    {
                        _foundationCells.Add(cell);
                    }
                }
            }
            MarkOutdated();
        }

        // A collapse changes dozens of cells at once -> one recalculation for all of them, not one for each.
        // The lists stay the same while a loop in Update goes through them and changes the world.
        private void OnCellChanged(Vector2Int cell)
        {
            MarkOutdated();
        }

        // A dug block can take the hold from blocks far away -> the whole world is worked out again
        private void MarkOutdated()
        {
            _isHoldOutdated = true;
            _isStrictHoldOutdated = true;
            _checkedCell = NoCell;
        }

        // The hold for cracking and all that follows from it, worked out only after a change of the world
        private void RefreshHold()
        {
            if (!_isHoldOutdated)
            {
                return;
            }
            _isHoldOutdated = false;
            _hold.Recalculate(NoCell);
            FindCrackingGroups();
            FindLooseRubble();
            FindLooseSupports();
        }

        // Only the foundation check reads the strict hold -> a collapse or a pour does not work it out
        private void RefreshStrictHold()
        {
            if (!_isStrictHoldOutdated)
            {
                return;
            }
            _isStrictHoldOutdated = false;
            _strictHold.Recalculate(NoCell);
        }

        private bool CheckFoundationWithout(Vector2Int cell)
        {
            RefreshStrictHold();
            _strictHoldAfterDig.Recalculate(cell);
            foreach (Vector2Int foundation in _foundationCells)
            {
                // Only the hold the dig takes counts, a foundation that hangs already would refuse every dig
                if (_strictHold.IsStable(foundation) && !_strictHoldAfterDig.IsStable(foundation))
                {
                    return false;
                }
            }
            return true;
        }

        // A block cracks when it does not hold and has room under it, a block that keeps cracking keeps its start
        private void FindCrackingGroups()
        {
            for (int x = 0; x < _world.Width; x++)
            {
                for (int y = 0; y < _world.Height; y++)
                {
                    var cell = new Vector2Int(x, y);
                    BlockType block = _world.GetBlock(cell);
                    bool cracks = block != null && !block.IsRubble && block != _foundation
                        && !_hold.IsStable(cell) && _world.IsEmpty(cell + Vector2Int.down);
                    _crackStartTimes[x, y] = cracks ? Mathf.Min(_crackStartTimes[x, y], Time.time) : Never;
                    _crackStages[x, y] = cracks ? _crackStages[x, y] : 0;
                    _isGrouped[x, y] = false;
                }
            }
            _crackingGroups.Clear();
            for (int x = 0; x < _world.Width; x++)
            {
                for (int y = 0; y < _world.Height; y++)
                {
                    var cell = new Vector2Int(x, y);
                    if (IsCracking(cell) && !_isGrouped[x, y])
                    {
                        _crackingGroups.Add(GroupFrom(cell));
                    }
                }
            }
            _nextFallTime = NextFallTime();
            CracksChanged?.Invoke();
            AnnounceCracks();
        }

        // Each stage of a group once, the blocks remember it because the groups are found again after every change of the world.
        // One block that had the stage is enough -> a block that joins a cracking group while the miner digs on is not announced.
        private void AnnounceCracks()
        {
            foreach (CrackingGroup group in _crackingGroups)
            {
                int stage = group.CanFall ? 2 : 1;
                bool isAnnounced = false;
                foreach (Vector2Int cell in group.Cells)
                {
                    isAnnounced |= _crackStages[cell.x, cell.y] >= stage;
                    _crackStages[cell.x, cell.y] = stage;
                }
                if (!isAnnounced)
                {
                    CrackStarted?.Invoke(group);
                }
            }
        }

        // Every cracking block the first one touches through others, the group takes the oldest start and the shortest warning
        private CrackingGroup GroupFrom(Vector2Int first)
        {
            var cells = new List<Vector2Int> { first };
            _isGrouped[first.x, first.y] = true;
            float startTime = _crackStartTimes[first.x, first.y];
            float warning = WarningOf(_world.GetBlock(first));
            // The list grows while it is read, every added block gets its neighbors looked at too
            for (int index = 0; index < cells.Count; index++)
            {
                Vector2Int cell = cells[index];
                startTime = Mathf.Min(startTime, _crackStartTimes[cell.x, cell.y]);
                warning = Mathf.Min(warning, WarningOf(_world.GetBlock(cell)));
                foreach (Vector2Int direction in Neighbors)
                {
                    Vector2Int neighbor = cell + direction;
                    if (_world.IsInside(neighbor) && IsCracking(neighbor) && !_isGrouped[neighbor.x, neighbor.y])
                    {
                        _isGrouped[neighbor.x, neighbor.y] = true;
                        cells.Add(neighbor);
                    }
                }
            }
            // A support that splits the group later leaves both parts their start
            foreach (Vector2Int cell in cells)
            {
                _crackStartTimes[cell.x, cell.y] = startTime;
            }
            return new CrackingGroup(cells, startTime, warning);
        }

        private bool IsCracking(Vector2Int cell)
        {
            return _crackStartTimes[cell.x, cell.y] != Never;
        }

        // Seconds, soft rock crumbles for long, hard rock cracks all at once
        private float WarningOf(BlockType block)
        {
            return _shortestWarningInSoil - _warningCutPerStability * (block.Stability - _soil.Stability);
        }

        // Never when no group still waits for the end of its warning
        private float NextFallTime()
        {
            float next = Never;
            foreach (CrackingGroup group in _crackingGroups)
            {
                if (!group.CanFall)
                {
                    next = Mathf.Min(next, group.FallTime);
                }
            }
            return next;
        }

        // A roll each whole second from the end of the warning, every block rolls on its own and one falling block is enough
        private bool RollsToFall(CrackingGroup group)
        {
            // Only the frame that crosses the second rolls, counted from FallTime -> new groups after a dig keep the beat
            float sinceFall = Time.time - group.FallTime;
            bool rolls = group.CanFall && Mathf.Floor(sinceFall) > Mathf.Floor(sinceFall - Time.deltaTime);
            // 1 minus the chance that no block falls
            return rolls && UnityEngine.Random.value < 1f - Mathf.Pow(1f - _collapseChancePerBlock, group.Cells.Count);
        }

        // Every block of the group crushes into rubble of its rock, which fills the room under it down to a block or the miner
        private void Collapse(CrackingGroup group)
        {
            foreach (Vector2Int cell in group.Cells)
            {
                Vector2Int landing = LandingOf(cell);
                var brokenLadders = new List<Vector2Int>();
                var brokenTorches = new List<Vector2Int>();
                for (Vector2Int filled = cell; filled.y >= landing.y; filled += Vector2Int.down)
                {
                    PlaceRubble(filled, _world.GetRock(cell).Rubble, brokenLadders, brokenTorches);
                }
                int distance = cell.y - landing.y;
                // On the body right under the block its rubble has nowhere to fall, the crushed block had no ladder or torch
                if (distance > 0)
                {
                    // All the rubble comes out of the crushed block, the top piece ends in it
                    RubbleFell?.Invoke(
                        new RubbleFall(landing, distance + 1, distance, distance, isPour: false, brokenLadders, brokenTorches)
                    );
                }
                // A support on the crushed block falls with it, the ceiling above then cracks with its own warning
                if (_world.HasSupport(cell + Vector2Int.up))
                {
                    _world.RemoveSupport(cell + Vector2Int.up);
                }
                // Only rubble stopped by the body falls on it, a crushed block under the feet leaves the miner standing unhurt
                if (_movement.Occupies(landing + Vector2Int.down))
                {
                    var piece = new FallingPiece(cell.y, 0f);
                    piece.Lower(distance);
                    _piecesOverMiner[landing] = piece;
                }
            }
            CeilingCollapsed?.Invoke(group);
        }

        // The rubble of a collapse hurts when it lands, a miner who got out from under it before that is not hurt
        private void LandOnMiner()
        {
            foreach (KeyValuePair<Vector2Int, FallingPiece> entry in _piecesOverMiner)
            {
                entry.Value.Fall(Time.deltaTime, _movement.FallAcceleration, _movement.MaxFallSpeed);
                if (entry.Value.Remaining <= 0f)
                {
                    _landed.Add(entry.Key);
                }
            }
            bool isMinerHit = false;
            // After the loop, a dictionary must not change while a loop goes through it
            foreach (Vector2Int cell in _landed)
            {
                _piecesOverMiner.Remove(cell);
                isMinerHit |= _movement.Occupies(cell + Vector2Int.down);
            }
            _landed.Clear();
            if (isMinerHit)
            {
                // A collapse hurts once, also when its rubble lands later on the other column of the body
                _piecesOverMiner.Clear();
                _health.Damage(_collapseDamage);
            }
        }

        // Rubble on the miner stays loose -> it pours as soon as the body leaves the cell under it
        private void FindLooseRubble()
        {
            _looseRubble.Clear();
            for (int x = 0; x < _world.Width; x++)
            {
                for (int y = 0; y < _world.Height; y++)
                {
                    var cell = new Vector2Int(x, y);
                    if (IsRubble(cell) && CanFallInto(cell + Vector2Int.down))
                    {
                        _looseRubble.Add(cell);
                    }
                }
            }
        }

        // Pouring rubble neither hurts nor warns, only a collapse does
        private void PourLooseRubble()
        {
            foreach (Vector2Int lowest in _looseRubble)
            {
                if (!_movement.Occupies(lowest + Vector2Int.down))
                {
                    Pour(lowest);
                }
            }
        }

        // The whole pile above the lowest piece falls, piece by piece from the bottom, each onto the one before.
        // Every piece keeps its rock -> the pile keeps the colors it fell with, in the same order.
        private void Pour(Vector2Int lowest)
        {
            Vector2Int landing = LandingOf(lowest);
            var brokenLadders = new List<Vector2Int>();
            var brokenTorches = new List<Vector2Int>();
            int height = 0;
            for (Vector2Int cell = lowest; IsRubble(cell); cell += Vector2Int.up)
            {
                BlockType piece = _world.GetBlock(cell);
                _world.RemoveBlock(cell);
                PlaceRubble(LandingOf(cell), piece, brokenLadders, brokenTorches);
                height++;
            }
            int distance = lowest.y - landing.y;
            // Rubble of a collapse still on its way follows a miner who climbs or falls down, it has not hurt yet
            if (_piecesOverMiner.Remove(lowest, out FallingPiece fallingPiece))
            {
                fallingPiece.Lower(distance);
                _piecesOverMiner[landing] = fallingPiece;
            }
            RubbleFell?.Invoke(
                new RubbleFall(landing, height, distance, distance + height - 1, isPour: true, brokenLadders, brokenTorches)
            );
        }

        // World breaks the ladder and the torch in the cell, the fall lists them -> RubbleFallView shows them until rubble reaches them
        private void PlaceRubble(Vector2Int cell, BlockType rubble, List<Vector2Int> brokenLadders, List<Vector2Int> brokenTorches)
        {
            if (_world.HasLadder(cell))
            {
                brokenLadders.Add(cell);
            }
            if (_world.HasTorch(cell))
            {
                brokenTorches.Add(cell);
            }
            _world.PlaceBlock(cell, rubble);
        }

        // A pile can reach the top of the world, above it is the sky
        private bool IsRubble(Vector2Int cell)
        {
            return _world.IsInside(cell) && !_world.IsEmpty(cell) && _world.GetBlock(cell).IsRubble;
        }

        // Rubble falls through empty cells down to a block, a support or the miner, a ladder on the way breaks under it
        private Vector2Int LandingOf(Vector2Int cell)
        {
            while (CanFallInto(cell + Vector2Int.down) && !_movement.Occupies(cell + Vector2Int.down))
            {
                cell += Vector2Int.down;
            }
            return cell;
        }

        // A support stands on the floor, the bottom cell is the only one with no support under it
        private void FindLooseSupports()
        {
            _looseSupports.Clear();
            for (int x = 0; x < _world.Width; x++)
            {
                for (int y = 0; y < _world.Height; y++)
                {
                    var cell = new Vector2Int(x, y);
                    if (_world.HasSupport(cell) && CanFallInto(cell + Vector2Int.down))
                    {
                        _looseSupports.Add(cell);
                    }
                }
            }
        }

        // A loose support falls and breaks at once, it waits for nothing as it hurts nothing
        private void BreakLooseSupports()
        {
            foreach (Vector2Int bottom in _looseSupports)
            {
                _world.RemoveSupport(bottom);
            }
        }

        // Rubble and supports fall only into a cell with no block and no support, the miner is up to the caller
        private bool CanFallInto(Vector2Int cell)
        {
            return _world.IsEmpty(cell) && !_world.HasSupport(cell);
        }
    }
}
