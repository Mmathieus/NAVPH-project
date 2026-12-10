using System;
using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Whether each block of World holds and how far it hangs from a column, by the rule for cracking or the strict one</summary>
    public class Hold
    {
        // Hang distance of a block that no column reaches through holding blocks
        private const int Unreachable = int.MaxValue;
        // The four cells that share a side with a cell
        private static readonly Vector2Int[] Sides = { Vector2Int.up, Vector2Int.down, Vector2Int.left, Vector2Int.right };

        private readonly World _world;
        // A support carries only while the block under it holds, the foundation check needs it
        private readonly bool _isStrict;
        // Indexed [x, y] as in World, steps sideways to a column down to the bottom or a support, 0 in the column itself
        private readonly int[,] _hangDistances;
        // Indexed the same, false in an empty cell
        private readonly bool[,] _isStable;
        // Blocks to settle again, kept for every recalculation
        private readonly Queue<Vector2Int> _unsettled = new Queue<Vector2Int>();
        // The bottom cell of each support on a block that is no column, in the strict hold it carries once that block holds
        private readonly List<Vector2Int> _hangingSupports = new List<Vector2Int>();
        // The cell whose block counts as gone in the recalculation
        private Vector2Int _dug;

        public Hold(World world, bool isStrict)
        {
            _world = world;
            _isStrict = isStrict;
            _hangDistances = new int[world.Width, world.Height];
            _isStable = new bool[world.Width, world.Height];
        }

        public bool IsStable(Vector2Int cell)
        {
            return _isStable[cell.x, cell.y];
        }

        /// <summary>The block in the dug cell counts as gone, a cell outside the world leaves the world as it is</summary>
        public void Recalculate(Vector2Int dug)
        {
            _dug = dug;
            _hangingSupports.Clear();
            // Columns first, then the hold spreads from them to the hanging blocks until no block holds better
            for (int x = 0; x < _world.Width; x++)
            {
                // The bottom of the world carries the lowest block
                bool isCarried = true;
                for (int y = 0; y < _world.Height; y++)
                {
                    var cell = new Vector2Int(x, y);
                    BlockType block = BlockAt(cell);
                    // An empty cell ends the column
                    bool isColumn = block != null && isCarried;
                    _hangDistances[x, y] = isColumn ? 0 : Unreachable;
                    _isStable[x, y] = isColumn;
                    if (block != null && !isColumn)
                    {
                        _unsettled.Enqueue(cell);
                    }
                    // Only the bottom cell of a support has a block under it
                    if (_isStrict && !isCarried && _world.HasSupport(cell) && BlockAt(cell + Vector2Int.down) != null)
                    {
                        _hangingSupports.Add(cell);
                    }
                    // A support carries the block above it like the bottom, its cells stay empty -> nothing hangs on them.
                    // In the strict hold only a support on a column, one on a hanging block may join later.
                    isCarried = isColumn || (_world.HasSupport(cell) && (isCarried || !_isStrict));
                }
            }
            // The strict hold lets a support on a hanging block join the columns once that block holds, in rounds until none joins
            do
            {
                Spread();
            }
            while (JoinHangingSupports());
        }

        // Every queued block takes the shortest hang, a block that holds better than before queues its neighbours
        private void Spread()
        {
            while (_unsettled.Count > 0)
            {
                Vector2Int cell = _unsettled.Dequeue();
                if (Settle(cell))
                {
                    QueueNeighbours(cell);
                }
            }
        }

        // The neighbours may now hang on the block or stand on it
        private void QueueNeighbours(Vector2Int cell)
        {
            foreach (Vector2Int side in Sides)
            {
                Vector2Int neighbour = cell + side;
                // A block at distance 0 holds and cannot do better, so neither can a column
                if (_world.IsInside(neighbour) && BlockAt(neighbour) != null && _hangDistances[neighbour.x, neighbour.y] != 0)
                {
                    _unsettled.Enqueue(neighbour);
                }
            }
        }

        // A support whose block holds now carries the blocks above it, true when one joined -> its column may hold more
        private bool JoinHangingSupports()
        {
            bool hasJoined = false;
            // From the end -> removing a support does not skip the next one
            for (int index = _hangingSupports.Count - 1; index >= 0; index--)
            {
                Vector2Int bottom = _hangingSupports[index];
                if (_isStable[bottom.x, bottom.y - 1])
                {
                    _hangingSupports.RemoveAt(index);
                    RaiseColumnAbove(bottom);
                    hasJoined = true;
                }
            }
            return hasJoined;
        }

        // The blocks on the support stand in a column up to an empty cell, a support higher up joins in its own round
        private void RaiseColumnAbove(Vector2Int bottom)
        {
            Vector2Int cell = bottom;
            while (_world.HasSupport(cell))
            {
                cell += Vector2Int.up;
            }
            while (_world.IsInside(cell) && BlockAt(cell) != null)
            {
                _hangDistances[cell.x, cell.y] = 0;
                _isStable[cell.x, cell.y] = true;
                QueueNeighbours(cell);
                cell += Vector2Int.up;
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
            bool holds = distance <= block.Stability || _isStable[cell.x, cell.y - 1];
            if (distance == _hangDistances[cell.x, cell.y] && holds == _isStable[cell.x, cell.y])
            {
                return false;
            }
            _hangDistances[cell.x, cell.y] = distance;
            _isStable[cell.x, cell.y] = holds;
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

        // No block in the dug cell -> it ends its column and is never settled
        private BlockType BlockAt(Vector2Int cell)
        {
            return cell == _dug ? null : _world.GetBlock(cell);
        }
    }
}
