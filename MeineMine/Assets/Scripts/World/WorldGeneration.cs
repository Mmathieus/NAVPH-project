using System;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Builds a new world at the start of the game and hands it to World</summary>
    public class WorldGeneration : MonoBehaviour
    {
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
        [SerializeField] private BlockType _foundation;
        [Tooltip("Blocks, centered in the world under the buildings")]
        [SerializeField] private int _foundationWidth = 34;
        [Tooltip("Blocks from the surface")]
        [SerializeField] private int _foundationDepth = 3;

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
            int left = (_width - _foundationWidth) / 2;
            for (int x = left; x < left + _foundationWidth; x++)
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

        private void PlaceOres(BlockType[,] blocks, BlockType[,] rocks, bool[,] caveCeilings)
        {
            foreach (OreRange range in _oreRanges)
            {
                for (int x = 0; x < _width; x++)
                {
                    for (int depth = range.TopDepth; depth < range.BottomDepth; depth++)
                    {
                        int row = RowOf(depth);
                        // Ranges overlap -> an ore replaces only rock, never another ore, the foundation or a cave.
                        // Never soil either (GDD 6.3), its waving boundary reaches into the coal range.
                        // Never an ore weaker than its rock in a cave ceiling, it would crack at the start of the game (GDD 6.3).
                        // UnityEngine.Random in full, System has a Random too.
                        if (blocks[x, row] == rocks[x, row] && !rocks[x, row].IsSpoil
                            && !(caveCeilings[x, row] && range.Ore.Stability < rocks[x, row].Stability)
                            && UnityEngine.Random.value < _oreDensity)
                        {
                            blocks[x, row] = range.Ore;
                        }
                    }
                }
            }
        }

        // Rows count up from the bottom of the world, the same as in World
        private int RowOf(int depth)
        {
            return _depth - 1 - depth;
        }
    }
}
