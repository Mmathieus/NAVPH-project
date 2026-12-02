using UnityEngine;
using UnityEngine.Tilemaps;

namespace MeineMine
{
    /// <summary>Draws World on tilemaps: blocks, back walls of dug cells, ores over their rock, edges and placed supplies</summary>
    public class WorldView : MonoBehaviour
    {
        // Bit order of the edge sheets from art/blocks.py, a frame index is the sum of the bits of its sides
        private static readonly Vector2Int[] EdgeSides = { Vector2Int.up, Vector2Int.right, Vector2Int.down, Vector2Int.left };

        [SerializeField] private World _world;
        [Tooltip("A cell its rubble still falls into is drawn as dug")]
        [SerializeField] private RubbleFallView _rubbleFalls;
        [Tooltip("The margin it shows past the world edge is drawn too, the world only goes on there")]
        [SerializeField] private CameraFollow _camera;
        [SerializeField] private Tilemap _blocks;
        [Tooltip("Only ore overlays, its renderer sorts above Blocks")]
        [SerializeField] private Tilemap _ores;
        [Tooltip("Back wall shadows and rock edges, its renderer sorts above Ores and under Ladders")]
        [SerializeField] private Tilemap _edges;
        [Tooltip("Only ladders, its renderer sorts under Supports")]
        [SerializeField] private Tilemap _ladders;
        [Tooltip("Only supports, its renderer sorts under Torches, its tile anchor is at the bottom of the cell")]
        [SerializeField] private Tilemap _supports;
        [Tooltip("Only torches, its renderer sorts under the miner, a torch hangs on a support")]
        [SerializeField] private Tilemap _torches;
        [Tooltip("Soil in the top row is drawn as grass")]
        [SerializeField] private BlockType _soil;
        [SerializeField] private TileBase _grass;
        [SerializeField] private TileBase _ladder;
        [Tooltip("Animated tile with the 4 frames of the flame")]
        [SerializeField] private TileBase _torch;
        [Tooltip("16 frames in the order of the sheet, BackWallShadow_0 first")]
        [SerializeField] private Sprite[] _backWallShadows;
        [Tooltip("16 frames in the order of the sheet, RockEdge_0 first")]
        [SerializeField] private Sprite[] _rockEdges;
        [Tooltip("3 frames for a support 1 to 3 blocks tall, Support_0 first")]
        [SerializeField] private Sprite[] _supportSprites;

        private Tile[] _backWallShadowTiles;
        private Tile[] _rockEdgeTiles;
        private Tile[] _supportTiles;

        private void Awake()
        {
            _backWallShadowTiles = TilesOf(_backWallShadows);
            _rockEdgeTiles = TilesOf(_rockEdges);
            _supportTiles = TilesOf(_supportSprites);
        }

        private void OnEnable()
        {
            _world.Filled += OnFilled;
            _world.CellChanged += OnCellChanged;
            _rubbleFalls.LookChanged += OnCellChanged;
        }

        private void OnDisable()
        {
            _world.Filled -= OnFilled;
            _world.CellChanged -= OnCellChanged;
            _rubbleFalls.LookChanged -= OnCellChanged;
        }

        private void OnFilled()
        {
            for (int x = -_camera.SideMargin; x < _world.Width + _camera.SideMargin; x++)
            {
                for (int y = -_camera.BottomMargin; y < _world.Height; y++)
                {
                    var cell = new Vector2Int(x, y);
                    if (_world.IsInside(cell))
                    {
                        DrawCell(cell);
                    }
                    else
                    {
                        DrawMarginCell(cell);
                    }
                }
            }
        }

        private void OnCellChanged(Vector2Int cell)
        {
            DrawCell(cell);
            // The edges of the neighbours depend on whether this cell is dug, in the margin too
            foreach (Vector2Int side in EdgeSides)
            {
                Vector2Int neighbour = cell + side;
                // Only the sky has no edge, every other neighbour of a cell in the world lies in the world or in the margin
                if (neighbour.y < _world.Height)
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
            _supports.SetTile((Vector3Int)cell, SupportTileOf(cell));
            _torches.SetTile((Vector3Int)cell, _world.HasTorch(cell) ? _torch : null);
        }

        /// <summary>A cell of the margin shows the rock of the nearest cell of the world, never dug and without ores</summary>
        private void DrawMarginCell(Vector2Int cell)
        {
            // Beside the world the cell in the same row, under it the bottom row
            var nearest = new Vector2Int(Mathf.Clamp(cell.x, 0, _world.Width - 1), Mathf.Max(cell.y, 0));
            BlockType rock = _world.GetRock(nearest);
            _blocks.SetTile((Vector3Int)cell, rock == _soil && _world.DepthOf(cell) == 0 ? _grass : rock.Tile);
            _edges.SetTile((Vector3Int)cell, EdgeTileOf(cell));
        }

        private TileBase BlockTileOf(Vector2Int cell)
        {
            if (_rubbleFalls.LooksEmpty(cell))
            {
                return _world.GetRock(cell).BackWallTile;
            }
            BlockType block = _world.GetBlock(cell);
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

        // A whole support is one sprite standing in its bottom cell, the cells above it get no tile
        private TileBase SupportTileOf(Vector2Int cell)
        {
            if (!_world.HasSupport(cell) || _world.HasSupport(cell + Vector2Int.down))
            {
                return null;
            }
            int height = 1;
            while (_world.HasSupport(cell + height * Vector2Int.up))
            {
                height++;
            }
            return _supportTiles[height - 1];
        }

        /// <summary>Shadow on the back wall of a dug cell along its solid sides, or the edge of a block along its dug sides</summary>
        private TileBase EdgeTileOf(Vector2Int cell)
        {
            bool isDug = _rubbleFalls.LooksEmpty(cell);
            int mask = 0;
            for (int side = 0; side < EdgeSides.Length; side++)
            {
                Vector2Int neighbour = cell + EdgeSides[side];
                // The sky above the surface is neither solid nor dug -> no shadow under it and no edge on the grass
                bool isOpposite = isDug
                    ? !_rubbleFalls.LooksEmpty(neighbour)
                    : _world.IsInside(neighbour) && _rubbleFalls.LooksEmpty(neighbour);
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
