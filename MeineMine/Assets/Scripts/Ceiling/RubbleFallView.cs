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
        [Tooltip("Only falling rubble, its renderer sorts above Edges, as high as Ladders: rubble breaks the ladders it falls on")]
        [SerializeField] private Tilemap _fallingRubble;
        [Tooltip("Blocks per second squared, how fast the fall speeds up, as the fall of the miner")]
        [SerializeField] private float _acceleration = 50f;
        [Tooltip("Blocks per second, the fall gets no faster, as the fall of the miner")]
        [SerializeField] private float _maxSpeed = 20f;
        [Tooltip("Seconds a piece of a collapse starts after the one under it, a collapse fills the room from the floor up")]
        [SerializeField] private float _pieceDelay = 0.05f;

        // By the cell each piece lands in
        private readonly Dictionary<Vector2Int, FallingPiece> _pieces = new Dictionary<Vector2Int, FallingPiece>();
        // Pieces whose rubble left its cell before they landed, by that cell -> a pour takes them on from where they are
        private readonly Dictionary<Vector2Int, FallingPiece> _lifted = new Dictionary<Vector2Int, FallingPiece>();
        // Cells of the pieces that landed in this frame, kept for every frame
        private readonly List<Vector2Int> _landed = new List<Vector2Int>();

        /// <summary>The cell started or stopped to look empty, World did not change</summary>
        public event Action<Vector2Int> LookChanged;

        private void OnEnable()
        {
            _world.CellChanged += OnCellChanged;
            _ceiling.RubbleFell += OnRubbleFell;
        }

        private void Update()
        {
            // A pour lifts its pieces and takes them on at once -> only dug pieces are left here
            _lifted.Clear();
            foreach (KeyValuePair<Vector2Int, FallingPiece> entry in _pieces)
            {
                entry.Value.Fall(Time.deltaTime, _acceleration, _maxSpeed);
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

        // World holds rubble in the cell of every piece -> a change there means the rubble was dug or pours on
        private void OnCellChanged(Vector2Int cell)
        {
            if (_pieces.Remove(cell, out FallingPiece piece))
            {
                _lifted[cell] = piece;
                _fallingRubble.SetTile((Vector3Int)cell, null);
            }
        }

        private void OnRubbleFell(RubbleFall fall)
        {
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
