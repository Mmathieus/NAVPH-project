using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Finds the time from the start to every cell the miner can stand in, only on routes he walks there and back</summary>
    public class RouteFinder
    {
        // Left and right, the moves sideways and onto a step go both ways
        private static readonly int[] Sides = { -1, 1 };

        private readonly World _world;
        // Seconds per block sideways
        private readonly float _tripTimePerBlock;
        // Seconds per step of stairs, up or down
        private readonly float _stairsTimePerBlock;
        // Seconds per block of a ladder, up or down
        private readonly float _climbTimePerBlock;
        // Seconds from the start, only for the cells a route leads to
        private readonly Dictionary<Vector2Int, float> _times = new Dictionary<Vector2Int, float>();
        // Cells waiting to be searched, sorted by their time -> the first one has the shortest time.
        // Vector2Int cannot be sorted -> the cell goes in as x and y, a set holds a value once and the cell keeps equal times apart.
        private readonly SortedSet<(float time, int x, int y)> _frontier = new SortedSet<(float time, int x, int y)>();

        public RouteFinder(World world, float tripTimePerBlock, float stairsTimePerBlock, float climbTimePerBlock)
        {
            _world = world;
            _tripTimePerBlock = tripTimePerBlock;
            _stairsTimePerBlock = stairsTimePerBlock;
            _climbTimePerBlock = climbTimePerBlock;
        }

        /// <summary>Finds the times from the start anew, by Dijkstra's algorithm over the cells the miner can stand in</summary>
        public void Find(Vector2Int start)
        {
            _times.Clear();
            Improve(start, 0f);
            while (_frontier.Count > 0)
            {
                // The shortest time waiting cannot get shorter, every other route to the cell is longer already
                (float time, int x, int y) first = _frontier.Min;
                _frontier.Remove(first);
                var cell = new Vector2Int(first.x, first.y);
                foreach (int side in Sides)
                {
                    var beside = new Vector2Int(cell.x + side, cell.y);
                    if (CanStand(beside))
                    {
                        Improve(beside, first.time + _tripTimePerBlock);
                    }
                    var stepUp = new Vector2Int(cell.x + side, cell.y + 1);
                    if (CanStep(cell, stepUp))
                    {
                        Improve(stepUp, first.time + _stairsTimePerBlock);
                    }
                    var stepDown = new Vector2Int(cell.x + side, cell.y - 1);
                    if (CanStep(stepDown, cell))
                    {
                        Improve(stepDown, first.time + _stairsTimePerBlock);
                    }
                }
                if (CanClimb(cell))
                {
                    Improve(cell + Vector2Int.up, first.time + _climbTimePerBlock);
                }
                if (CanClimb(cell + Vector2Int.down))
                {
                    Improve(cell + Vector2Int.down, first.time + _climbTimePerBlock);
                }
            }
        }

        /// <summary>Seconds from the start of the last Find, false when no route leads to the cell</summary>
        public bool TryGetTime(Vector2Int cell, out float time)
        {
            return _times.TryGetValue(cell, out time);
        }

        // A shorter time replaces the time found before, the cell then waits with the new one
        private void Improve(Vector2Int cell, float time)
        {
            if (_times.TryGetValue(cell, out float known))
            {
                if (known <= time)
                {
                    return;
                }
                _frontier.Remove((known, cell.x, cell.y));
            }
            _times[cell] = time;
            _frontier.Add((time, cell.x, cell.y));
        }

        // The body 1 x 2 fits and a block, a rung at the feet or a rung under them holds it, as in MinerMovement
        private bool CanStand(Vector2Int cell)
        {
            return _world.IsEmpty(cell) && _world.IsEmpty(cell + Vector2Int.up)
                && (!_world.IsEmpty(cell + Vector2Int.down) || _world.HasLadder(cell) || _world.HasLadder(cell + Vector2Int.down));
        }

        // Up a step 1 block high and down it, both cells on a block -> the miner steps up only off a block and onto one.
        // The body rises with an empty cell above the head, down the step it walks through the same cells.
        private bool CanStep(Vector2Int lower, Vector2Int upper)
        {
            return CanStand(lower) && CanStand(upper)
                && !_world.IsEmpty(lower + Vector2Int.down) && !_world.IsEmpty(upper + Vector2Int.down)
                && _world.IsEmpty(lower + 2 * Vector2Int.up);
        }

        // A rung at the feet takes the miner 1 block up and back down
        private bool CanClimb(Vector2Int lower)
        {
            return _world.HasLadder(lower) && CanStand(lower) && CanStand(lower + Vector2Int.up);
        }
    }
}
