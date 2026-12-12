using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Tilemaps;

namespace MeineMine
{
    /// <summary>Shows the rubble of Ceiling falling smoothly, a cell looks empty until its piece lands</summary>
    public class RubbleFallView : MonoBehaviour
    {
        [SerializeField] private World _world;
        [SerializeField] private Ceiling _ceiling;
        [Tooltip("Rubble falls with the acceleration and top speed of the miner")]
        [SerializeField] private MinerMovement _movement;
        [Tooltip("Rubble falls on while the picture darkens, the game stands then")]
        [SerializeField] private Blackout _blackout;
        [Tooltip("Only falling rubble, its renderer sorts above Ladders, as high as Supports: rubble never falls into a support")]
        [SerializeField] private Tilemap _fallingRubble;
        [Tooltip("Seconds a piece of a collapse starts after the one under it, a collapse fills the room from the floor up")]
        [SerializeField] private float _pieceDelay = 0.05f;

        // By the cell each piece lands in
        private readonly Dictionary<Vector2Int, FallingPiece> _pieces = new Dictionary<Vector2Int, FallingPiece>();
        // Pieces whose rubble left its cell before they landed, by that cell -> a pour takes them on from where they are
        private readonly Dictionary<Vector2Int, FallingPiece> _lifted = new Dictionary<Vector2Int, FallingPiece>();
        // Where the lowest piece of each pour lands
        private readonly HashSet<Vector2Int> _pourLandings = new HashSet<Vector2Int>();
        // Cells of the pieces that landed in this frame, kept for every frame
        private readonly List<Vector2Int> _landed = new List<Vector2Int>();
        // Ladders and torches the rubble broke, shown until the first piece reaches their cell
        private readonly HashSet<Vector2Int> _brokenLadders = new HashSet<Vector2Int>();
        private readonly HashSet<Vector2Int> _brokenTorches = new HashSet<Vector2Int>();

        /// <summary>Torches the rubble broke, World has none of them, they shine until the first piece reaches them</summary>
        public IReadOnlyCollection<Vector2Int> BrokenTorches => _brokenTorches;
        /// <summary>The look of the cell changed, World did not change</summary>
        public event Action<Vector2Int> LookChanged;
        /// <summary>The lowest piece of a pour landed in the cell, the rubble of a collapse does not count</summary>
        public event Action<Vector2Int> PourLanded;

        private void OnEnable()
        {
            _world.CellChanged += OnCellChanged;
            _ceiling.RubbleFell += OnRubbleFell;
        }

        private void Update()
        {
            // A pour lifts its pieces and takes them on at once -> only dug pieces are left here
            _lifted.Clear();
            // A fatal collapse stops the game time when it lands on the miner, the rest of it still falls in the blackout.
            // A pause holds it in the air.
            float seconds = _blackout.IsPlaying ? Time.unscaledDeltaTime : Time.deltaTime;
            foreach (KeyValuePair<Vector2Int, FallingPiece> entry in _pieces)
            {
                entry.Value.Fall(seconds, _movement.FallAcceleration, _movement.MaxFallSpeed);
                HideReached(entry.Key, entry.Value);
                if (entry.Value.Remaining > 0f)
                {
                    Draw(entry.Key, entry.Value);
                }
                else
                {
                    _landed.Add(entry.Key);
                }
            }
            // After the loop, a dictionary must not change while a loop goes through it
            foreach (Vector2Int cell in _landed)
            {
                _pieces.Remove(cell);
                _fallingRubble.SetTile((Vector3Int)cell, null);
                LookChanged?.Invoke(cell);
                if (_pourLandings.Remove(cell))
                {
                    PourLanded?.Invoke(cell);
                }
            }
            _landed.Clear();
        }

        private void OnDisable()
        {
            _world.CellChanged -= OnCellChanged;
            _ceiling.RubbleFell -= OnRubbleFell;
        }

        /// <summary>Whether the cell has no block to see, rubble on its way there does not count yet</summary>
        public bool LooksEmpty(Vector2Int cell)
        {
            return _world.IsEmpty(cell) || _pieces.ContainsKey(cell);
        }

        /// <summary>Whether the cell has a ladder to see, in World or broken by rubble that has not reached it yet</summary>
        public bool ShowsLadder(Vector2Int cell)
        {
            return _world.HasLadder(cell) || _brokenLadders.Contains(cell);
        }

        /// <summary>Whether the cell has a torch to see, like ShowsLadder</summary>
        public bool ShowsTorch(Vector2Int cell)
        {
            return _world.HasTorch(cell) || _brokenTorches.Contains(cell);
        }

        // World holds rubble in the cell of every piece -> a change there means the rubble was dug or pours on
        private void OnCellChanged(Vector2Int cell)
        {
            if (_pieces.Remove(cell, out FallingPiece piece))
            {
                _lifted[cell] = piece;
                // Dug out in the air it never lands, a pour that takes it on adds its new landing
                _pourLandings.Remove(cell);
                _fallingRubble.SetTile((Vector3Int)cell, null);
                // The rubble that broke them is gone from the cell, they go with it
                _brokenLadders.Remove(cell);
                _brokenTorches.Remove(cell);
                // WorldView may have drawn the cell before this listener -> it draws it again without them
                LookChanged?.Invoke(cell);
            }
        }

        private void OnRubbleFell(RubbleFall fall)
        {
            _brokenLadders.UnionWith(fall.BrokenLadders);
            _brokenTorches.UnionWith(fall.BrokenTorches);
            if (fall.IsPour)
            {
                _pourLandings.Add(fall.Landing);
            }
            // Every piece is added before the first event -> a listener sees the whole column at once
            for (int row = 0; row < fall.Height; row++)
            {
                Vector2Int cell = fall.Landing + row * Vector2Int.up;
                FallingPiece piece = PieceFor(cell, fall);
                _pieces[cell] = piece;
                // A piece is drawn by the tile of its landing cell -> its look does not change when it lands
                _fallingRubble.SetTile((Vector3Int)cell, _world.GetBlock(cell).Tile);
                Draw(cell, piece);
            }
            for (int row = 0; row < fall.Height; row++)
            {
                LookChanged?.Invoke(fall.Landing + row * Vector2Int.up);
            }
        }

        // The piece that was still falling into the cell the rubble came from, or a new one
        private FallingPiece PieceFor(Vector2Int cell, RubbleFall fall)
        {
            if (!_lifted.TryGetValue(cell + fall.Distance * Vector2Int.up, out FallingPiece piece))
            {
                int highestRow = fall.Landing.y + fall.HighestStart;
                // Rows the piece starts above the crushed block, 0 in a pour -> a pouring pile falls together
                int rowsAbove = Mathf.Max(cell.y + fall.Distance - highestRow, 0);
                piece = new FallingPiece(highestRow, rowsAbove * _pieceDelay);
            }
            piece.Lower(fall.Distance);
            return piece;
        }

        // The ladder and torch the rubble broke disappear when the first piece reaches their cell -> no piece falls through them
        private void HideReached(Vector2Int landing, FallingPiece piece)
        {
            // Rubble lay above the start of the piece -> every broken one from its bottom up to the highest row is one it reached
            for (int row = Mathf.FloorToInt(landing.y + piece.Remaining); row <= piece.HighestRow; row++)
            {
                var cell = new Vector2Int(landing.x, row);
                bool hadLadder = _brokenLadders.Remove(cell);
                bool hadTorch = _brokenTorches.Remove(cell);
                if (hadLadder || hadTorch)
                {
                    LookChanged?.Invoke(cell);
                }
            }
        }

        // Moves the piece up from its landing cell by the rest of its fall
        private void Draw(Vector2Int cell, FallingPiece piece)
        {
            // Part of the piece still above the crushed block, a collapse has more rubble than room where it comes from.
            // The piece is squeezed by it -> rubble never shows above the crushed block, the squeeze is too fast to see.
            float above = Mathf.Clamp01(cell.y + piece.Remaining - piece.HighestRow);
            _fallingRubble.SetTransformMatrix(
                (Vector3Int)cell,
                Matrix4x4.TRS((piece.Remaining - above / 2f) * Vector3.up, Quaternion.identity, new Vector3(1f, 1f - above, 1f))
            );
        }
    }
}
