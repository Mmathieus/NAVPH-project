using System;
using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Works out which blocks of the world hold and how far each hangs from a column down to the bottom</summary>
    public class Ceiling : MonoBehaviour
    {
        // Hang distance of a block that no column reaches through holding blocks
        private const int Unreachable = int.MaxValue;
        // The four cells that share a side with a cell
        private static readonly Vector2Int[] Sides = { Vector2Int.up, Vector2Int.down, Vector2Int.left, Vector2Int.right };

        [SerializeField] private World _world;
        [Tooltip("Always holds, but a column only when it reaches the bottom like any block")]
        [SerializeField] private BlockType _foundation;

        // Blocks to settle again, kept for every recalculation
        private readonly Queue<Vector2Int> _unsettled = new Queue<Vector2Int>();
        // Indexed [x, y] as in World, steps sideways to a column down to the bottom, 0 in the column itself
        private int[,] _hangDistances;
        // Indexed the same, false in an empty cell
        private bool[,] _isStable;

        private void OnEnable()
        {
            _world.Filled += OnFilled;
            _world.CellChanged += OnCellChanged;
        }

        private void OnDisable()
        {
            _world.Filled -= OnFilled;
            _world.CellChanged -= OnCellChanged;
        }

#if UNITY_EDITOR
        // Temporary check in Play mode until TODO A: red over each block that does not hold, its hang distance on each hanging one
        private void OnDrawGizmos()
        {
            // Outside Play mode the world is not filled
            if (_isStable == null)
            {
                return;
            }
            Gizmos.color = new Color(1f, 0f, 0f, 0.5f);
            var style = new GUIStyle { normal = { textColor = Color.white } };
            for (int x = 0; x < _world.Width; x++)
            {
                for (int y = 0; y < _world.Height; y++)
                {
                    int distance = _hangDistances[x, y];
                    if (_world.IsEmpty(new Vector2Int(x, y)) || distance == 0)
                    {
                        continue;
                    }
                    if (!_isStable[x, y])
                    {
                        Gizmos.DrawCube(new Vector3(x + 0.5f, y + 0.5f), Vector3.one);
                    }
                    // The label hangs from its top left corner -> the top left corner of the cell
                    UnityEditor.Handles.Label(new Vector3(x, y + 1f), distance == Unreachable ? "-" : $"{distance}", style);
                }
            }
        }
#endif

        /// <summary>Whether the block holds, never in an empty cell</summary>
        public bool IsStable(Vector2Int cell)
        {
            return _isStable[cell.x, cell.y];
        }

        private void OnFilled()
        {
            _hangDistances = new int[_world.Width, _world.Height];
            _isStable = new bool[_world.Width, _world.Height];
            Recalculate();
        }

        // A dug block can take the hold from blocks far away -> the whole world again, it takes a fraction of a millisecond
        private void OnCellChanged(Vector2Int cell)
        {
            Recalculate();
        }

        // Columns first, then the hold spreads from them to the hanging blocks until no block holds better
        private void Recalculate()
        {
            for (int x = 0; x < _world.Width; x++)
            {
                // The bottom of the world carries the lowest block
                bool isColumn = true;
                for (int y = 0; y < _world.Height; y++)
                {
                    var cell = new Vector2Int(x, y);
                    BlockType block = _world.GetBlock(cell);
                    // An empty cell ends the column
                    isColumn = block != null && isColumn;
                    _hangDistances[x, y] = isColumn ? 0 : Unreachable;
                    _isStable[x, y] = isColumn;
                    if (block != null && !isColumn)
                    {
                        _unsettled.Enqueue(cell);
                    }
                }
            }
            while (_unsettled.Count > 0)
            {
                Vector2Int cell = _unsettled.Dequeue();
                if (!Settle(cell))
                {
                    continue;
                }
                // The neighbours may now hang on the block or stand on it
                foreach (Vector2Int side in Sides)
                {
                    Vector2Int neighbour = cell + side;
                    // A block at distance 0 holds and cannot do better, so neither can a column
                    if (_world.IsInside(neighbour) && !_world.IsEmpty(neighbour) && _hangDistances[neighbour.x, neighbour.y] != 0)
                    {
                        _unsettled.Enqueue(neighbour);
                    }
                }
            }
        }

        // Takes the shortest hang through holding neighbours, true when the block now holds better than before
        private bool Settle(Vector2Int cell)
        {
            int distance = Unreachable;
            foreach (Vector2Int side in Sides)
            {
                int through = HangDistanceOf(cell + side);
                if (through != Unreachable)
                {
                    // Only the steps sideways count, up and down are free
                    distance = Math.Min(distance, through + Math.Abs(side.x));
                }
            }
            BlockType block = _world.GetBlock(cell);
            // The lowest block is always a column -> a settled block has a cell under it
            bool isStable = block == _foundation || distance <= block.Stability || IsStable(cell + Vector2Int.down);
            if (distance == _hangDistances[cell.x, cell.y] && isStable == _isStable[cell.x, cell.y])
            {
                return false;
            }
            _hangDistances[cell.x, cell.y] = distance;
            _isStable[cell.x, cell.y] = isStable;
            return true;
        }

        // Nothing hangs on a block that does not hold
        private int HangDistanceOf(Vector2Int cell)
        {
            if (!_world.IsInside(cell))
            {
                // Beside the world is its edge, a column down to the bottom, above it the sky
                return cell.y < _world.Height ? 0 : Unreachable;
            }
            return _isStable[cell.x, cell.y] ? _hangDistances[cell.x, cell.y] : Unreachable;
        }
    }
}
