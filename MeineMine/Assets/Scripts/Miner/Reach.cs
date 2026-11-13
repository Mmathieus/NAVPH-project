using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Tells which blocks and empty cells the miner reaches, never through a wall into the next tunnel or cave</summary>
    public class Reach
    {
        // The four cells that share a side with a cell
        private static readonly Vector2Int[] Sides = { Vector2Int.up, Vector2Int.down, Vector2Int.left, Vector2Int.right };

        private readonly World _world;
        // Blocks, from the middle of the miner to the middle of a cell
        private readonly float _distance;

        public Reach(World world, float distance)
        {
            _world = world;
            _distance = distance;
        }

        /// <summary>Whether the block is within reach and borders an empty cell the miner gets to without digging</summary>
        public bool CanReach(Vector2Int minerCell, Vector2Int block)
        {
            if (!IsWithin(minerCell, block))
            {
                return false;
            }
            HashSet<Vector2Int> connected = ConnectedCells(minerCell);
            foreach (Vector2Int side in Sides)
            {
                if (connected.Contains(block + side))
                {
                    return true;
                }
            }
            return false;
        }

        /// <summary>Whether the cell is empty, within reach and connected to the miner through empty cells</summary>
        public bool CanReachEmpty(Vector2Int minerCell, Vector2Int cell)
        {
            // Only empty cells within reach get connected -> a block or a cell out of reach is never among them
            return ConnectedCells(minerCell).Contains(cell);
        }

        // Empty cells within reach, connected to the feet through empty cells within reach, found by a breadth-first search
        private HashSet<Vector2Int> ConnectedCells(Vector2Int minerCell)
        {
            // The miner always stands in empty cells -> the search starts in the cell of the feet
            var connected = new HashSet<Vector2Int> { minerCell };
            var frontier = new Queue<Vector2Int>();
            frontier.Enqueue(minerCell);
            while (frontier.Count > 0)
            {
                Vector2Int cell = frontier.Dequeue();
                foreach (Vector2Int side in Sides)
                {
                    Vector2Int next = cell + side;
                    // Add returns false for a cell found before -> each cell is searched once
                    if (IsWithin(minerCell, next) && _world.IsEmpty(next) && connected.Add(next))
                    {
                        frontier.Enqueue(next);
                    }
                }
            }
            return connected;
        }

        private bool IsWithin(Vector2Int minerCell, Vector2Int cell)
        {
            // The body is 1 x 2 blocks -> its middle lies on the top edge of the cell of the feet
            return Vector2.Distance(minerCell + new Vector2(0.5f, 1f), cell + new Vector2(0.5f, 0.5f)) <= _distance;
        }
    }
}
