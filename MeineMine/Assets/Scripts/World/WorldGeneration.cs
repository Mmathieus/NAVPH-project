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
            // Blocks start as a copy of the rocks, the foundation and ores then replace some of them
            var blocks = (BlockType[,])rocks.Clone();
            PlaceFoundation(blocks);
            PlaceOres(blocks, rocks);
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

        private void PlaceOres(BlockType[,] blocks, BlockType[,] rocks)
        {
            foreach (OreRange range in _oreRanges)
            {
                for (int x = 0; x < _width; x++)
                {
                    for (int depth = range.TopDepth; depth < range.BottomDepth; depth++)
                    {
                        int row = RowOf(depth);
                        // Ranges overlap -> an ore replaces only rock, never another ore or the foundation.
                        // Never soil either (GDD 6.3), its waving boundary reaches into the coal range.
                        // UnityEngine.Random in full, System has a Random too.
                        if (blocks[x, row] == rocks[x, row] && !rocks[x, row].IsSpoil && UnityEngine.Random.value < _oreDensity)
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
