using System;
using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Holds the block in each cell of the world grid, the rock of the layer there, the ladders, supports and torches</summary>
    public class World : MonoBehaviour
    {
        // Indexed [x, y], y = 0 is the bottom row, null is an empty cell
        private BlockType[,] _blocks;
        // Rock of the layer in each cell, indexed the same, it never changes
        private BlockType[,] _rocks;
        // Indexed the same, a cell with a ladder stays empty for walking and digging
        private bool[,] _ladders;
        // Indexed the same, every cell a support fills from the floor to the ceiling, it stays empty like a ladder
        private bool[,] _supports;
        // Cells with a torch, a set and not a grid -> the lighting goes through the torches without searching the whole world
        private HashSet<Vector2Int> _torches;
        // Asked for every cell of the world -> kept here, GetLength on each ask is slow
        private int _width;
        private int _height;

        /// <summary>Steps to the four cells that share a side with a cell</summary>
        public static Vector2Int[] Sides { get; } = new[] { Vector2Int.up, Vector2Int.down, Vector2Int.left, Vector2Int.right };
        public int Width => _width;
        public int Height => _height;
        public IReadOnlyCollection<Vector2Int> TorchCells => _torches;

        public event Action Filled;
        public event Action<Vector2Int> CellChanged;

        public void Fill(BlockType[,] blocks, BlockType[,] rocks)
        {
            _blocks = blocks;
            _rocks = rocks;
            _width = blocks.GetLength(0);
            _height = blocks.GetLength(1);
            _ladders = new bool[Width, Height];
            _supports = new bool[Width, Height];
            _torches = new HashSet<Vector2Int>();
            Filled?.Invoke();
        }

        public void RemoveBlock(Vector2Int cell)
        {
            _blocks[cell.x, cell.y] = null;
            CellChanged?.Invoke(cell);
        }

        /// <summary>The caller checks that the cell is empty and inside the world, a ladder or torch there breaks under the block</summary>
        public void PlaceBlock(Vector2Int cell, BlockType block)
        {
            _blocks[cell.x, cell.y] = block;
            _ladders[cell.x, cell.y] = false;
            _torches.Remove(cell);
            CellChanged?.Invoke(cell);
        }

        /// <summary>The caller checks that the cell is empty and inside the world</summary>
        public void PlaceLadder(Vector2Int cell)
        {
            _ladders[cell.x, cell.y] = true;
            CellChanged?.Invoke(cell);
        }

        /// <summary>Outside the world never, the cursor and the head of the miner can be in the sky</summary>
        public bool HasLadder(Vector2Int cell)
        {
            return IsInside(cell) && _ladders[cell.x, cell.y];
        }

        /// <summary>The caller checks that the cells from the bottom up are empty and inside the world, with a ceiling above them</summary>
        public void PlaceSupport(Vector2Int bottom, int height)
        {
            // Every cell is marked before the first event -> a listener sees the whole support at once
            for (int row = 0; row < height; row++)
            {
                _supports[bottom.x, bottom.y + row] = true;
            }
            for (int row = 0; row < height; row++)
            {
                CellChanged?.Invoke(new Vector2Int(bottom.x, bottom.y + row));
            }
        }

        /// <summary>Removes the whole support standing on the bottom cell</summary>
        public void RemoveSupport(Vector2Int bottom)
        {
            int height = 0;
            while (HasSupport(bottom + height * Vector2Int.up))
            {
                height++;
            }
            // Every cell is cleared before the first event, as in PlaceSupport
            for (int row = 0; row < height; row++)
            {
                _supports[bottom.x, bottom.y + row] = false;
            }
            for (int row = 0; row < height; row++)
            {
                CellChanged?.Invoke(new Vector2Int(bottom.x, bottom.y + row));
            }
        }

        /// <summary>Outside the world never, like HasLadder</summary>
        public bool HasSupport(Vector2Int cell)
        {
            return IsInside(cell) && _supports[cell.x, cell.y];
        }

        /// <summary>The caller checks that the cell is empty and inside the world, a torch already there is replaced</summary>
        public void PlaceTorch(Vector2Int cell)
        {
            _torches.Add(cell);
            CellChanged?.Invoke(cell);
        }

        public void RemoveTorch(Vector2Int cell)
        {
            _torches.Remove(cell);
            CellChanged?.Invoke(cell);
        }

        /// <summary>Outside the world never, no torch is placed there</summary>
        public bool HasTorch(Vector2Int cell)
        {
            return _torches.Contains(cell);
        }

        public BlockType GetBlock(Vector2Int cell)
        {
            return _blocks[cell.x, cell.y];
        }

        /// <summary>Rock of the layer in the cell, whatever block lies there</summary>
        public BlockType GetRock(Vector2Int cell)
        {
            return _rocks[cell.x, cell.y];
        }

        /// <summary>Blocks of the type in the whole world, it goes through every cell -> only on a rare event</summary>
        public int CountOf(BlockType block)
        {
            int count = 0;
            // foreach goes through every cell of a 2D array
            foreach (BlockType cellBlock in _blocks)
            {
                if (cellBlock == block)
                {
                    count++;
                }
            }
            return count;
        }

        /// <summary>Whether the cell lies in the grid of the world, not in its edge or in the sky</summary>
        public bool IsInside(Vector2Int cell)
        {
            return cell.x >= 0 && cell.x < Width && cell.y >= 0 && cell.y < Height;
        }

        /// <summary>Whether the cell has no block, outside the world only the sky above the surface is empty</summary>
        public bool IsEmpty(Vector2Int cell)
        {
            // The world edge is a wall at the sides and a floor under the bottom
            if (cell.x < 0 || cell.x >= Width || cell.y < 0)
            {
                return false;
            }
            return cell.y >= Height || _blocks[cell.x, cell.y] == null;
        }

        /// <summary>Blocks from the surface, the top row has depth 0</summary>
        public int DepthOf(Vector2Int cell)
        {
            return Height - 1 - cell.y;
        }
    }
}
