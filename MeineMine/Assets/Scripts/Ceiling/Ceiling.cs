using System;
using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Works out which blocks hold and crack, collapses the cracking ones, pours loose rubble and breaks loose supports</summary>
    public class Ceiling : MonoBehaviour
    {
        // Hang distance of a block that no column reaches through holding blocks
        private const int Unreachable = int.MaxValue;
        // Time of what has not happened, a block that does not crack has it as its crack start
        private const float Never = float.PositiveInfinity;
        // The four cells that share a side with a cell
        private static readonly Vector2Int[] Sides = { Vector2Int.up, Vector2Int.down, Vector2Int.left, Vector2Int.right };
        // The eight cells that share a side or a corner with a cell, cracking blocks touching like this fall together
        private static readonly Vector2Int[] Neighbours =
        {
            Vector2Int.up, Vector2Int.down, Vector2Int.left, Vector2Int.right,
            new Vector2Int(-1, 1), new Vector2Int(1, 1), new Vector2Int(-1, -1), new Vector2Int(1, -1),
        };
        // Outside the world -> no block counts as dug, the hold of the world as it is
        private static readonly Vector2Int NoCell = new Vector2Int(-1, -1);

        [SerializeField] private World _world;
        [Tooltip("Rubble stops on the body, only a collapse onto it hurts")]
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

        // Blocks to settle again, kept for every recalculation
        private readonly Queue<Vector2Int> _unsettled = new Queue<Vector2Int>();
        // The bottom cell of each support on a block that is no column, in the strict hold it carries once that block holds
        private readonly List<Vector2Int> _hangingSupports = new List<Vector2Int>();
        private readonly List<CrackingGroup> _crackingGroups = new List<CrackingGroup>();
        // The lowest piece of each loose pile, rubble with an empty cell under it
        private readonly List<Vector2Int> _looseRubble = new List<Vector2Int>();
        // The bottom cell of each support with an empty cell under it
        private readonly List<Vector2Int> _looseSupports = new List<Vector2Int>();
        // Every foundation block, it is never dug and never falls -> found once
        private readonly List<Vector2Int> _foundationCells = new List<Vector2Int>();
        // Indexed [x, y] as in World, steps sideways to a column down to the bottom or a support, 0 in the column itself
        private int[,] _hangDistances;
        // Indexed the same, false in an empty cell
        private bool[,] _isStable;
        // Indexed the same, the strict hold for the foundation check: a support carries only while the block under it holds
        private int[,] _hangDistancesForFoundation;
        private bool[,] _isStableForFoundation;
        // Indexed the same, the strict hold as if the block the miner digs were gone -> the dig is refused before it takes the hold
        private int[,] _hangDistancesAfterDig;
        private bool[,] _isStableAfterDig;
        // Indexed the same, when the group of the block started to crack, Never when it does not crack
        private float[,] _crackStartTimes;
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
            // The second stage comes with time, not with a change of the world
            if (Time.time >= _nextFallTime)
            {
                _nextFallTime = NextFallTime();
                CracksChanged?.Invoke();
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
            _hangDistances = new int[_world.Width, _world.Height];
            _isStable = new bool[_world.Width, _world.Height];
            _hangDistancesForFoundation = new int[_world.Width, _world.Height];
            _isStableForFoundation = new bool[_world.Width, _world.Height];
            _hangDistancesAfterDig = new int[_world.Width, _world.Height];
            _isStableAfterDig = new bool[_world.Width, _world.Height];
            _crackStartTimes = new float[_world.Width, _world.Height];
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
            Recalculate(_hangDistances, _isStable, NoCell, isStrict: false);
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
            Recalculate(_hangDistancesForFoundation, _isStableForFoundation, NoCell, isStrict: true);
        }

        private bool CheckFoundationWithout(Vector2Int cell)
        {
            RefreshStrictHold();
            Recalculate(_hangDistancesAfterDig, _isStableAfterDig, cell, isStrict: true);
            foreach (Vector2Int foundation in _foundationCells)
            {
                // Only the hold the dig takes counts, a foundation that hangs already would refuse every dig
                if (_isStableForFoundation[foundation.x, foundation.y] && !_isStableAfterDig[foundation.x, foundation.y])
                {
                    return false;
                }
            }
            return true;
        }

        // Columns first, then the hold spreads from them to the hanging blocks until no block holds better.
        // The strict hold lets a support on a hanging block join the columns only once that block holds, in rounds until none joins.
        // Fills the two arrays, the block in the dug cell counts as gone.
        private void Recalculate(int[,] hangDistances, bool[,] isStable, Vector2Int dug, bool isStrict)
        {
            _hangingSupports.Clear();
            for (int x = 0; x < _world.Width; x++)
            {
                // The bottom of the world carries the lowest block
                bool isCarried = true;
                for (int y = 0; y < _world.Height; y++)
                {
                    var cell = new Vector2Int(x, y);
                    BlockType block = BlockAt(cell, dug);
                    // An empty cell ends the column
                    bool isColumn = block != null && isCarried;
                    hangDistances[x, y] = isColumn ? 0 : Unreachable;
                    isStable[x, y] = isColumn;
                    if (block != null && !isColumn)
                    {
                        _unsettled.Enqueue(cell);
                    }
                    // Only the bottom cell of a support has a block under it
                    if (isStrict && !isCarried && _world.HasSupport(cell) && BlockAt(cell + Vector2Int.down, dug) != null)
                    {
                        _hangingSupports.Add(cell);
                    }
                    // A support carries the block above it like the bottom, its cells stay empty -> nothing hangs on them.
                    // In the strict hold only a support on a column, one on a hanging block may join later.
                    isCarried = isColumn || (_world.HasSupport(cell) && (isCarried || !isStrict));
                }
            }
            do
            {
                Spread(hangDistances, isStable, dug);
            }
            while (JoinHangingSupports(hangDistances, isStable, dug));
        }

        // Every queued block takes the shortest hang, a block that holds better than before queues its neighbours
        private void Spread(int[,] hangDistances, bool[,] isStable, Vector2Int dug)
        {
            while (_unsettled.Count > 0)
            {
                Vector2Int cell = _unsettled.Dequeue();
                if (Settle(cell, hangDistances, isStable))
                {
                    QueueNeighbours(cell, hangDistances, dug);
                }
            }
        }

        // The neighbours may now hang on the block or stand on it
        private void QueueNeighbours(Vector2Int cell, int[,] hangDistances, Vector2Int dug)
        {
            foreach (Vector2Int side in Sides)
            {
                Vector2Int neighbour = cell + side;
                // A block at distance 0 holds and cannot do better, so neither can a column
                if (_world.IsInside(neighbour) && BlockAt(neighbour, dug) != null && hangDistances[neighbour.x, neighbour.y] != 0)
                {
                    _unsettled.Enqueue(neighbour);
                }
            }
        }

        // A support whose block holds now carries the blocks above it, true when one joined -> its column may hold more
        private bool JoinHangingSupports(int[,] hangDistances, bool[,] isStable, Vector2Int dug)
        {
            bool hasJoined = false;
            // From the end -> removing a support does not skip the next one
            for (int index = _hangingSupports.Count - 1; index >= 0; index--)
            {
                Vector2Int bottom = _hangingSupports[index];
                if (isStable[bottom.x, bottom.y - 1])
                {
                    _hangingSupports.RemoveAt(index);
                    RaiseColumnAbove(bottom, hangDistances, isStable, dug);
                    hasJoined = true;
                }
            }
            return hasJoined;
        }

        // The blocks on the support stand in a column up to an empty cell, a support higher up joins in its own round
        private void RaiseColumnAbove(Vector2Int bottom, int[,] hangDistances, bool[,] isStable, Vector2Int dug)
        {
            Vector2Int cell = bottom;
            while (_world.HasSupport(cell))
            {
                cell += Vector2Int.up;
            }
            while (_world.IsInside(cell) && BlockAt(cell, dug) != null)
            {
                hangDistances[cell.x, cell.y] = 0;
                isStable[cell.x, cell.y] = true;
                QueueNeighbours(cell, hangDistances, dug);
                cell += Vector2Int.up;
            }
        }

        // Takes the shortest hang through holding neighbours, true when the block now holds better than before
        private bool Settle(Vector2Int cell, int[,] hangDistances, bool[,] isStable)
        {
            int distance = Unreachable;
            foreach (Vector2Int side in Sides)
            {
                int through = HangDistanceOf(cell + side, hangDistances, isStable);
                if (through != Unreachable)
                {
                    // Only the steps sideways count, up and down are free
                    distance = Math.Min(distance, through + Math.Abs(side.x));
                }
            }
            BlockType block = _world.GetBlock(cell);
            // The lowest block is always a column -> a settled block has a cell under it
            bool holds = distance <= block.Stability || isStable[cell.x, cell.y - 1];
            if (distance == hangDistances[cell.x, cell.y] && holds == isStable[cell.x, cell.y])
            {
                return false;
            }
            hangDistances[cell.x, cell.y] = distance;
            isStable[cell.x, cell.y] = holds;
            return true;
        }

        // Nothing hangs on a block that does not hold
        private int HangDistanceOf(Vector2Int cell, int[,] hangDistances, bool[,] isStable)
        {
            if (!_world.IsInside(cell))
            {
                // Beside the world is its edge, a column down to the bottom, above it the sky
                return cell.y < _world.Height ? 0 : Unreachable;
            }
            return isStable[cell.x, cell.y] ? hangDistances[cell.x, cell.y] : Unreachable;
        }

        // No block in the dug cell -> it ends its column and is never settled
        private BlockType BlockAt(Vector2Int cell, Vector2Int dug)
        {
            return cell == dug ? null : _world.GetBlock(cell);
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
                        && !_isStable[x, y] && _world.IsEmpty(cell + Vector2Int.down);
                    _crackStartTimes[x, y] = cracks ? Mathf.Min(_crackStartTimes[x, y], Time.time) : Never;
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
        }

        // Every cracking block the first one touches through others, the group takes the oldest start and the shortest warning
        private CrackingGroup GroupFrom(Vector2Int first)
        {
            var cells = new List<Vector2Int> { first };
            _isGrouped[first.x, first.y] = true;
            float startTime = _crackStartTimes[first.x, first.y];
            float warning = WarningOf(_world.GetBlock(first));
            // The list grows while it is read, every added block gets its neighbours looked at too
            for (int index = 0; index < cells.Count; index++)
            {
                Vector2Int cell = cells[index];
                startTime = Mathf.Min(startTime, _crackStartTimes[cell.x, cell.y]);
                warning = Mathf.Min(warning, WarningOf(_world.GetBlock(cell)));
                foreach (Vector2Int direction in Neighbours)
                {
                    Vector2Int neighbour = cell + direction;
                    if (_world.IsInside(neighbour) && IsCracking(neighbour) && !_isGrouped[neighbour.x, neighbour.y])
                    {
                        _isGrouped[neighbour.x, neighbour.y] = true;
                        cells.Add(neighbour);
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
            bool isMinerHit = false;
            foreach (Vector2Int cell in group.Cells)
            {
                Vector2Int landing = LandingOf(cell);
                for (Vector2Int filled = cell; filled.y >= landing.y; filled += Vector2Int.down)
                {
                    _world.PlaceBlock(filled, _world.GetRock(cell).Rubble);
                }
                int distance = cell.y - landing.y;
                // On the body right under the block its rubble has nowhere to fall
                if (distance > 0)
                {
                    // All the rubble comes out of the crushed block, the top piece ends in it
                    RubbleFell?.Invoke(new RubbleFall(landing, distance + 1, distance, distance));
                }
                // A support on the crushed block falls with it, the ceiling above then cracks with its own warning
                if (_world.HasSupport(cell + Vector2Int.up))
                {
                    _world.RemoveSupport(cell + Vector2Int.up);
                }
                // Only rubble stopped by the body falls on it, a crushed block under the feet leaves the miner standing unhurt
                isMinerHit |= _movement.Occupies(landing + Vector2Int.down);
            }
            if (isMinerHit)
            {
                _health.Damage(_collapseDamage);
            }
            CeilingCollapsed?.Invoke(group);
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
        // Every piece keeps its rock -> the pile keeps the colours it fell with, in the same order.
        private void Pour(Vector2Int lowest)
        {
            Vector2Int landing = LandingOf(lowest);
            int height = 0;
            for (Vector2Int cell = lowest; IsRubble(cell); cell += Vector2Int.up)
            {
                BlockType piece = _world.GetBlock(cell);
                _world.RemoveBlock(cell);
                _world.PlaceBlock(LandingOf(cell), piece);
                height++;
            }
            int distance = lowest.y - landing.y;
            RubbleFell?.Invoke(new RubbleFall(landing, height, distance, distance + height - 1));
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
