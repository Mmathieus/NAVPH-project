using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Tells which blocks and empty cells the miner reaches, never through a wall into the next tunnel or cave</summary>
    public class Reach
    {
        private readonly World _world;
        // Blocks, from the middle of the miner to the middle of a cell
        private readonly float _distance;
        // Empty cells within reach, connected to the feet through empty cells within reach.
        // Kept and cleared for every search, a new set in every frame of digging would be garbage.
        private readonly HashSet<Vector2Int> _connected = new HashSet<Vector2Int>();
        // Found cells whose neighbors are still to be searched, empty after every search
        private readonly Queue<Vector2Int> _frontier = new Queue<Vector2Int>();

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
            FindConnected(minerCell);
            foreach (Vector2Int side in World.Sides)
            {
                if (_connected.Contains(block + side))
                {
                    return true;
                }
            }
            return false;
        }

        /// <summary>Whether the cell is empty, within reach and connected to the miner through empty cells</summary>
        public bool CanReachEmpty(Vector2Int minerCell, Vector2Int cell)
        {
            FindConnected(minerCell);
            // Only empty cells within reach get connected -> a block or a cell out of reach is never among them
            return _connected.Contains(cell);
        }

        // Fills _connected by a breadth-first search
        private void FindConnected(Vector2Int minerCell)
        {
            _connected.Clear();
            // The miner always stands in empty cells -> the search starts in the cell of the feet
            _connected.Add(minerCell);
            _frontier.Enqueue(minerCell);
            while (_frontier.Count > 0)
            {
                Vector2Int cell = _frontier.Dequeue();
                foreach (Vector2Int side in World.Sides)
                {
                    Vector2Int next = cell + side;
                    // Add returns false for a cell found before -> each cell is searched once
                    if (IsWithin(minerCell, next) && _world.IsEmpty(next) && _connected.Add(next))
                    {
                        _frontier.Enqueue(next);
                    }
                }
            }
        }

        private bool IsWithin(Vector2Int minerCell, Vector2Int cell)
        {
            // The body is 1 x 2 blocks -> its middle lies on the top edge of the cell of the feet
            return Vector2.Distance(minerCell + new Vector2(0.5f, 1f), cell + new Vector2(0.5f, 0.5f)) <= _distance;
        }
    }
}
