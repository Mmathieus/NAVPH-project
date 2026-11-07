using UnityEngine;
using UnityEngine.Tilemaps;

namespace MeineMine
{
    /// <summary>Draws the blocks of World on a tilemap</summary>
    public class WorldView : MonoBehaviour
    {
        [SerializeField] private World _world;
        [SerializeField] private Tilemap _blocks;
        [Tooltip("Soil in the top row is drawn as grass")]
        [SerializeField] private BlockType _soil;
        [SerializeField] private TileBase _grass;

        private void OnEnable()
        {
            _world.Filled += OnFilled;
        }

        private void OnDisable()
        {
            _world.Filled -= OnFilled;
        }

        private void OnFilled()
        {
            for (int x = 0; x < _world.Width; x++)
            {
                for (int y = 0; y < _world.Height; y++)
                {
                    var cell = new Vector2Int(x, y);
                    _blocks.SetTile((Vector3Int)cell, TileOf(cell));
                }
            }
        }

        private TileBase TileOf(Vector2Int cell)
        {
            BlockType block = _world.GetBlock(cell);
            if (block == null)
            {
                return null;
            }
            if (block == _soil && _world.DepthOf(cell) == 0)
            {
                return _grass;
            }
            return block.Tile;
        }
    }
}
