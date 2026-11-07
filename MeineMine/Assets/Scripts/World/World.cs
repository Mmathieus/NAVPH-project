using System;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Holds which block lies in each cell of the world grid</summary>
    public class World : MonoBehaviour
    {
        // Indexed [x, y], y = 0 is the bottom row, null is an empty cell
        private BlockType[,] _blocks;

        public int Width => _blocks.GetLength(0);
        public int Height => _blocks.GetLength(1);

        public event Action Filled;

        public void Fill(BlockType[,] blocks)
        {
            _blocks = blocks;
            Filled?.Invoke();
        }

        public BlockType GetBlock(Vector2Int cell)
        {
            return _blocks[cell.x, cell.y];
        }

        /// <summary>Blocks from the surface, the top row has depth 0</summary>
        public int DepthOf(Vector2Int cell)
        {
            return Height - 1 - cell.y;
        }
    }
}
