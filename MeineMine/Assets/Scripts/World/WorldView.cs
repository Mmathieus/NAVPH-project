using UnityEngine;
using UnityEngine.Tilemaps;

namespace MeineMine
{
    /// <summary>Draws World on tilemaps: blocks, back walls of dug cells, ores over their rock, edges and ladders on their own</summary>
    public class WorldView : MonoBehaviour
    {
        // Bit order of the edge sheets from art/blocks.py, a frame index is the sum of the bits of its sides
        private static readonly Vector2Int[] EdgeSides = { Vector2Int.up, Vector2Int.right, Vector2Int.down, Vector2Int.left };

        [SerializeField] private World _world;
        [SerializeField] private Tilemap _blocks;
        [Tooltip("Only ore overlays, its renderer sorts above Blocks")]
        [SerializeField] private Tilemap _ores;
        [Tooltip("Back wall shadows and rock edges, its renderer sorts above Ores and under Ladders")]
        [SerializeField] private Tilemap _edges;
        [Tooltip("Only ladders, its renderer sorts under the miner")]
        [SerializeField] private Tilemap _ladders;
        [Tooltip("Soil in the top row is drawn as grass")]
        [SerializeField] private BlockType _soil;
        [SerializeField] private TileBase _grass;
        [SerializeField] private TileBase _ladder;
        [Tooltip("16 frames in the order of the sheet, BackWallShadow_0 first")]
        [SerializeField] private Sprite[] _backWallShadows;
        [Tooltip("16 frames in the order of the sheet, RockEdge_0 first")]
        [SerializeField] private Sprite[] _rockEdges;

        private Tile[] _backWallShadowTiles;
        private Tile[] _rockEdgeTiles;

        private void Awake()
        {
            _backWallShadowTiles = TilesOf(_backWallShadows);
            _rockEdgeTiles = TilesOf(_rockEdges);
        }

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
            // The edges of the neighbours depend on whether this cell is dug
            foreach (Vector2Int side in EdgeSides)
            {
                Vector2Int neighbour = cell + side;
                if (_world.IsInside(neighbour))
                {
                    _edges.SetTile((Vector3Int)neighbour, EdgeTileOf(neighbour));
                }
            }
        }

        private void DrawCell(Vector2Int cell)
        {
            _blocks.SetTile((Vector3Int)cell, BlockTileOf(cell));
            _ores.SetTile((Vector3Int)cell, OreTileOf(cell));
            _edges.SetTile((Vector3Int)cell, EdgeTileOf(cell));
            _ladders.SetTile((Vector3Int)cell, _world.HasLadder(cell) ? _ladder : null);
        }

        private TileBase BlockTileOf(Vector2Int cell)
        {
            BlockType block = _world.GetBlock(cell);
            if (block == null)
            {
                return _world.GetRock(cell).BackWallTile;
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

        /// <summary>Shadow on the back wall of a dug cell along its solid sides, or the edge of a block along its dug sides</summary>
        private TileBase EdgeTileOf(Vector2Int cell)
        {
            bool isDug = _world.IsEmpty(cell);
            int mask = 0;
            for (int side = 0; side < EdgeSides.Length; side++)
            {
                Vector2Int neighbour = cell + EdgeSides[side];
                // The sky above the surface is neither solid nor dug -> no shadow under it and no edge on the grass
                bool isOpposite = isDug
                    ? !_world.IsEmpty(neighbour)
                    : _world.IsInside(neighbour) && _world.IsEmpty(neighbour);
                if (isOpposite)
                {
                    mask |= 1 << side;
                }
            }
            // Frame 0 is empty, no tile is cheaper than a transparent one
            if (mask == 0)
            {
                return null;
            }
            return isDug ? _backWallShadowTiles[mask] : _rockEdgeTiles[mask];
        }

        /// <summary>Plain tile for each sprite, created at runtime instead of 16 tile assets per sheet</summary>
        private static Tile[] TilesOf(Sprite[] sprites)
        {
            var tiles = new Tile[sprites.Length];
            for (int index = 0; index < sprites.Length; index++)
            {
                tiles[index] = ScriptableObject.CreateInstance<Tile>();
                tiles[index].sprite = sprites[index];
            }
            return tiles;
        }
    }
}
