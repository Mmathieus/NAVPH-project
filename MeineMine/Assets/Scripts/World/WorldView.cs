using UnityEngine;
using UnityEngine.Tilemaps;

namespace MeineMine
{
    /// <summary>Draws the blocks of World on tilemaps, an ore as an overlay over the rock of its cell, ladders on their own</summary>
    public class WorldView : MonoBehaviour
    {
        [SerializeField] private World _world;
        [SerializeField] private Tilemap _blocks;
        [Tooltip("Only ore overlays, its renderer sorts above Blocks")]
        [SerializeField] private Tilemap _ores;
        [Tooltip("Only ladders, its renderer sorts under the miner")]
        [SerializeField] private Tilemap _ladders;
        [Tooltip("Soil in the top row is drawn as grass")]
        [SerializeField] private BlockType _soil;
        [SerializeField] private TileBase _grass;
        [SerializeField] private TileBase _ladder;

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

        private void OnFilled()
        {
            for (int x = 0; x < _world.Width; x++)
            {
                for (int y = 0; y < _world.Height; y++)
                {
                    DrawCell(new Vector2Int(x, y));
                }
            }
        }

        private void OnCellChanged(Vector2Int cell)
        {
            DrawCell(cell);
        }

        private void DrawCell(Vector2Int cell)
        {
            _blocks.SetTile((Vector3Int)cell, BlockTileOf(cell));
            _ores.SetTile((Vector3Int)cell, OreTileOf(cell));
            _ladders.SetTile((Vector3Int)cell, _world.HasLadder(cell) ? _ladder : null);
        }

        private TileBase BlockTileOf(Vector2Int cell)
        {
            BlockType block = _world.GetBlock(cell);
            if (block == null)
            {
                return null;
            }
            if (block.IsOre)
            {
                return _world.GetRock(cell).Tile;
            }
            if (block == _soil && _world.DepthOf(cell) == 0)
            {
                return _grass;
            }
            return block.Tile;
        }

        private TileBase OreTileOf(Vector2Int cell)
        {
            BlockType block = _world.GetBlock(cell);
            return block != null && block.IsOre ? block.Tile : null;
        }
    }
}
