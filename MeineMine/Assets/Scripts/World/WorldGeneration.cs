using System;
using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Builds a new world at the start of the game and hands it to World</summary>
    public class WorldGeneration : MonoBehaviour
    {
        // The four cells that share a side with a cell
        private static readonly Vector2Int[] Sides = { Vector2Int.up, Vector2Int.down, Vector2Int.left, Vector2Int.right };

        [SerializeField] private World _world;
        [Tooltip("Blocks")]
        [SerializeField] private int _width = 128;
        [Tooltip("Blocks")]
        [SerializeField] private int _depth = 100;
        [Tooltip("From the surface down, the last one must reach the bottom of the world")]
        [SerializeField] private Layer[] _layers;
        [Tooltip("Blocks up and down from the bottom depth of a layer")]
        [SerializeField] private int _boundaryWave = 3;
        [Tooltip("Blocks, roughly the width of one rise and fall of a layer boundary")]
        [SerializeField] private float _boundaryWaveLength = 24f;
        [Tooltip("Fewest caves in a world")]
        [SerializeField] private int _minCaveCount = 6;
        [Tooltip("Most caves in a world")]
        [SerializeField] private int _maxCaveCount = 10;
        [Tooltip("Blocks, the lowest a cave is in any of its columns")]
        [SerializeField] private int _minCaveHeight = 3;
        [Tooltip("Blocks, the highest a cave is in any of its columns")]
        [SerializeField] private int _maxCaveHeight = 5;
        [Tooltip("Blocks of rock between two caves and between a cave and the world edge")]
        [SerializeField] private int _caveSpacing = 5;
        [SerializeField] private OreRange[] _oreRanges;
        [Tooltip("Share of the cells in its depth range that each ore takes, 0.07 is 7 %")]
        [Range(0f, 1f)]
        [SerializeField] private float _oreDensity = 0.07f;
        [Tooltip("Blocks, the shortest vein of an ore or diamonds")]
        [SerializeField] private int _minVeinLength = 3;
        [Tooltip("Blocks, the longest vein of an ore or diamonds")]
        [SerializeField] private int _maxVeinLength = 8;
        [Tooltip("Diamonds lie in veins as ores, only their count is fixed")]
        [SerializeField] private OreRange _diamondRange;
        [Tooltip("Pieces in the world, 3 x the diamonds of contract 11 (GDD 6.3) -> rewrite it with the contract")]
        [SerializeField] private int _diamondCount = 15;
        [Tooltip("Coal for the first contract at both ends of the foundation, where a new player starts digging (GDD 6.3)")]
        [SerializeField] private OreRange _guaranteedCoalRange;
        [Tooltip("Pieces at each end of the foundation")]
        [SerializeField] private int _guaranteedCoalCount = 10;
        [Tooltip("Blocks, columns outward from each end of the foundation")]
        [SerializeField] private int _guaranteedCoalWidth = 12;
        [SerializeField] private BlockType _foundation;
        [Tooltip("Blocks, centered in the world under the buildings")]
        [SerializeField] private int _foundationWidth = 34;
        [Tooltip("Blocks from the surface")]
        [SerializeField] private int _foundationDepth = 3;

        // Leftmost column of the foundation
        private int FoundationLeft => (_width - _foundationWidth) / 2;

        private void Start()
        {
            var rocks = new BlockType[_width, _depth];
            PlaceLayers(rocks);
            // Blocks start as a copy of the rocks, the foundation, caves and ores then replace some of them
            var blocks = (BlockType[,])rocks.Clone();
            PlaceFoundation(blocks);
            // Indexed as the blocks, true in the rock over a cave that its ceiling hangs on
            var caveCeilings = new bool[_width, _depth];
            // Ores after caves -> they see where a ceiling is
            PlaceCaves(blocks, rocks, caveCeilings);
            PlaceOres(blocks, rocks, caveCeilings);
            _world.Fill(blocks, rocks);
        }

        private void PlaceLayers(BlockType[,] rocks)
        {
            // Checks the Inspector values, cells under a short last layer would stay without a rock
            if (_layers[_layers.Length - 1].BottomDepth < _depth)
            {
                throw new InvalidOperationException($"The last layer does not reach the bottom of the world at depth {_depth}");
            }
            // Depth where the next layer starts in each column, the surface for the first one
            var tops = new int[_width];
            foreach (Layer layer in _layers)
            {
                // Own row of the noise for each boundary -> boundaries wave independently of each other
                float noiseRow = UnityEngine.Random.Range(0f, 1000f);
                for (int x = 0; x < _width; x++)
                {
                    // The bottom of the world is not a boundary between layers -> it stays flat
                    int bottom = layer.BottomDepth < _depth ? layer.BottomDepth + BoundaryWaveAt(x, noiseRow) : _depth;
                    for (int depth = tops[x]; depth < bottom; depth++)
                    {
                        rocks[x, RowOf(depth)] = layer.Rock;
                    }
                    tops[x] = bottom;
                }
            }
        }

        // Blocks up (negative) or down (positive) from the bottom depth of a layer in column x
        private int BoundaryWaveAt(int x, float noiseRow)
        {
            // PerlinNoise gives about 0 to 1 -> shifted to about -1 to 1
            float wave = Mathf.PerlinNoise(x / _boundaryWaveLength, noiseRow) * 2f - 1f;
            // PerlinNoise can slightly overshoot 0 to 1 -> clamped to keep the GDD limit
            return Mathf.Clamp(Mathf.RoundToInt(wave * _boundaryWave), -_boundaryWave, _boundaryWave);
        }

        private void PlaceFoundation(BlockType[,] blocks)
        {
            for (int x = FoundationLeft; x < FoundationLeft + _foundationWidth; x++)
            {
                for (int depth = 0; depth < _foundationDepth; depth++)
                {
                    blocks[x, RowOf(depth)] = _foundation;
                }
            }
        }

        // Caves side by side from left to right, they share no column -> the ceiling of each hangs on columns down to the bottom
        private void PlaceCaves(BlockType[,] blocks, BlockType[,] rocks, bool[,] caveCeilings)
        {
            int count = UnityEngine.Random.Range(_minCaveCount, _maxCaveCount + 1);
            var caveRocks = new BlockType[count];
            int slack;
            // Many wide caves may not fit the world -> their rocks are chosen again, with GDD numbers it is rare
            do
            {
                int totalWidth = 0;
                for (int cave = 0; cave < count; cave++)
                {
                    // The first layer is the soil, caves lie under it (GDD 6.3)
                    caveRocks[cave] = _layers[UnityEngine.Random.Range(1, _layers.Length)].Rock;
                    totalWidth += CaveWidthOf(caveRocks[cave]);
                }
                // Columns left over beyond the spacing between the caves and at both world edges
                slack = _width - totalWidth - _caveSpacing * (count + 1);
            }
            while (slack < 0);
            // Random cut points split the left over columns among the gaps
            var cuts = new int[count];
            for (int cave = 0; cave < count; cave++)
            {
                cuts[cave] = UnityEngine.Random.Range(0, slack + 1);
            }
            Array.Sort(cuts);
            // Left column of the next cave before its share of the left over columns
            int left = _caveSpacing;
            for (int cave = 0; cave < count; cave++)
            {
                PlaceCave(blocks, rocks, caveCeilings, left + cuts[cave], caveRocks[cave]);
                left += CaveWidthOf(caveRocks[cave]) + _caveSpacing;
            }
        }

        // An uneven hollow, its bottom and top move at most a block from column to column (GDD 6.3)
        private void PlaceCave(BlockType[,] blocks, BlockType[,] rocks, bool[,] caveCeilings, int left, BlockType rock)
        {
            int width = CaveWidthOf(rock);
            // Depths of the lowest and the highest empty cell in each column, counted from the lowest one in the first column
            var bottoms = new int[width];
            var tops = new int[width];
            tops[0] = 1 - UnityEngine.Random.Range(_minCaveHeight, _maxCaveHeight + 1);
            for (int column = 1; column < width; column++)
            {
                bottoms[column] = bottoms[column - 1] + UnityEngine.Random.Range(-1, 2);
                // The clamp moves the top by at most a block too, the height range is always within reach
                tops[column] = Mathf.Clamp(
                    tops[column - 1] + UnityEngine.Random.Range(-1, 2),
                    bottoms[column] + 1 - _maxCaveHeight,
                    bottoms[column] + 1 - _minCaveHeight
                );
            }
            // The ceiling is all rock over the cave from a block above its highest empty cell.
            // The ceiling moves up and down -> the hold from the walls comes down through the rock above it.
            int highest = Mathf.Min(tops);
            int lowest = Mathf.Max(bottoms);
            // Random depths until the whole ceiling lies in the rock of the cave.
            // Only the ceiling hangs, the walls and the floor hold as columns down to the bottom -> they may be a deeper layer.
            int firstBottom;
            bool fits;
            do
            {
                // Inside the world: the ceiling from depth 0, the lowest empty cell down to the bottom row
                firstBottom = UnityEngine.Random.Range(1 - highest, _depth - lowest);
                fits = true;
                for (int column = 0; column < width; column++)
                {
                    for (int depth = firstBottom + highest - 1; depth < firstBottom + tops[column]; depth++)
                    {
                        fits &= rocks[left + column, RowOf(depth)] == rock;
                    }
                }
            }
            while (!fits);
            for (int column = 0; column < width; column++)
            {
                for (int depth = firstBottom + highest - 1; depth < firstBottom + tops[column]; depth++)
                {
                    caveCeilings[left + column, RowOf(depth)] = true;
                }
                for (int depth = firstBottom + tops[column]; depth <= firstBottom + bottoms[column]; depth++)
                {
                    blocks[left + column, RowOf(depth)] = null;
                }
            }
        }

        // As wide as the ceiling holds, up to stability steps from the wall on each side
        private int CaveWidthOf(BlockType rock)
        {
            return 2 * rock.Stability;
        }

        // Guaranteed coal, ores and diamonds by one rule, only the area and the count of pieces differ (GDD 6.3)
        private void PlaceOres(BlockType[,] blocks, BlockType[,] rocks, bool[,] caveCeilings)
        {
            // The guaranteed coal first -> the other ores take none of its cells, it always has room for all its pieces
            foreach (int left in new[] { FoundationLeft - _guaranteedCoalWidth, FoundationLeft + _foundationWidth })
            {
                RectInt band = AreaOf(_guaranteedCoalRange, left, _guaranteedCoalWidth);
                PlaceVeins(blocks, rocks, caveCeilings, _guaranteedCoalRange.Ore, band, _guaranteedCoalCount);
            }
            foreach (OreRange range in _oreRanges)
            {
                RectInt area = AreaOf(range, 0, _width);
                // A share of all cells in the depth range of the ore
                PlaceVeins(blocks, rocks, caveCeilings, range.Ore, area, Mathf.RoundToInt(area.width * area.height * _oreDensity));
            }
            PlaceVeins(blocks, rocks, caveCeilings, _diamondRange.Ore, AreaOf(_diamondRange, 0, _width), _diamondCount);
        }

        // Cells of the depth range in width columns from the left one, as x and depth
        private RectInt AreaOf(OreRange range, int left, int width)
        {
            return new RectInt(left, range.TopDepth, width, range.BottomDepth - range.TopDepth);
        }

        // Veins in the area until the ore has exactly count pieces there
        private void PlaceVeins(BlockType[,] blocks, BlockType[,] rocks, bool[,] caveCeilings, BlockType ore, RectInt area, int count)
        {
            while (count > 0)
            {
                // At least the shortest vein stays for the rest -> the last vein is not shorter than the others
                int length = count <= _maxVeinLength
                    ? count
                    : UnityEngine.Random.Range(_minVeinLength, Mathf.Min(_maxVeinLength, count - _minVeinLength) + 1);
                count -= PlaceVein(blocks, rocks, caveCeilings, ore, area, length);
            }
        }

        // A random walk from a random cell of the area, each step to a cell sharing a side.
        // Returns the pieces placed, fewer than the length when no cell around can take the ore.
        private int PlaceVein(BlockType[,] blocks, BlockType[,] rocks, bool[,] caveCeilings, BlockType ore, RectInt area, int length)
        {
            // A cell here is x and depth, the arrays get the row from RowOf as everywhere in the generation
            Vector2Int cell;
            do
            {
                cell = new Vector2Int(UnityEngine.Random.Range(area.xMin, area.xMax), UnityEngine.Random.Range(area.yMin, area.yMax));
            }
            while (!CanHoldOre(blocks, rocks, caveCeilings, ore, area, cell));
            blocks[cell.x, RowOf(cell.y)] = ore;
            for (int placed = 1; placed < length; placed++)
            {
                // A cell with the ore already fails CanHoldOre -> the walk never steps back into its vein
                var steps = new List<Vector2Int>();
                foreach (Vector2Int side in Sides)
                {
                    if (CanHoldOre(blocks, rocks, caveCeilings, ore, area, cell + side))
                    {
                        steps.Add(cell + side);
                    }
                }
                if (steps.Count == 0)
                {
                    return placed;
                }
                cell = steps[UnityEngine.Random.Range(0, steps.Count)];
                blocks[cell.x, RowOf(cell.y)] = ore;
            }
            return length;
        }

        private bool CanHoldOre(BlockType[,] blocks, BlockType[,] rocks, bool[,] caveCeilings, BlockType ore, RectInt area, Vector2Int cell)
        {
            // The whole vein lies in its area, the area lies in the depth range of the ore (GDD 6.3)
            if (!area.Contains(cell))
            {
                return false;
            }
            int row = RowOf(cell.y);
            // Ranges overlap -> an ore replaces only rock, never another ore, the foundation or a cave.
            // Never soil either (GDD 6.3), its waving boundary reaches into the coal range.
            // Never an ore weaker than its rock in a cave ceiling, it would crack at the start of the game (GDD 6.3).
            return blocks[cell.x, row] == rocks[cell.x, row] && !rocks[cell.x, row].IsSpoil
                && !(caveCeilings[cell.x, row] && ore.Stability < rocks[cell.x, row].Stability);
        }

        // Rows count up from the bottom of the world, the same as in World
        private int RowOf(int depth)
        {
            return _depth - 1 - depth;
        }
    }
}
