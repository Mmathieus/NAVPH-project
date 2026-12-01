using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Tilemaps;

namespace MeineMine
{
    /// <summary>Throws chips of the dug block toward the miner at every hit, each in the colour of one pixel of the block</summary>
    public class DebrisView : MonoBehaviour
    {
        // Pixels on a side of a block sprite
        private const int BlockPixels = 16;
        // Blocks from the feet of the miner to the middle of the body, 2 blocks tall
        private const float BodyMiddle = 1f;

        [Tooltip("Its progress shows the block being dug, the hit that digs it out is BlockDug")]
        [SerializeField] private MinerDigging _digging;
        [Tooltip("Its Hit comes at the hits before the one that digs the block out")]
        [SerializeField] private MinerAnimation _animation;
        [SerializeField] private MinerMovement _movement;
        [Tooltip("Rock, grass and rubble, their sprites give the colours of the chips")]
        [SerializeField] private Tilemap _blocks;
        [Tooltip("Ore overlays, a chip from a grain of the ore takes its colour")]
        [SerializeField] private Tilemap _ores;
        [SerializeField] private ParticleSystem _debris;
        [Tooltip("Fewest chips of one hit")]
        [SerializeField] private int _minCount = 3;
        [Tooltip("Most chips of one hit")]
        [SerializeField] private int _maxCount = 5;
        [Tooltip("Fewest chips of the hit that digs the block out, it breaks apart")]
        [SerializeField] private int _minBreakCount = 6;
        [Tooltip("Most chips of the hit that digs the block out")]
        [SerializeField] private int _maxBreakCount = 10;
        [Tooltip("Blocks per second, slowest chip at the start of its flight")]
        [SerializeField] private float _minSpeed = 2f;
        [Tooltip("Blocks per second, fastest chip at the start of its flight")]
        [SerializeField] private float _maxSpeed = 4f;
        [Tooltip("Degrees a chip turns away from the way to the miner, to either side")]
        [SerializeField] private float _spread = 40f;

        // Colours of the pixels of each sprite, read from its texture once
        private readonly Dictionary<Sprite, Color[]> _pixels = new Dictionary<Sprite, Color[]>();
        // Sprites of the block being dug, read every frame while it still lies on the Tilemaps -> BlockDug comes once it is gone
        private Sprite _dugBlock;
        // Null in a cell without an ore
        private Sprite _dugOre;

        private void OnEnable()
        {
            _digging.DigProgressed += OnDigProgressed;
            _digging.BlockDug += OnBlockDug;
            _animation.Hit += OnHit;
        }

        private void OnDisable()
        {
            _digging.DigProgressed -= OnDigProgressed;
            _digging.BlockDug -= OnBlockDug;
            _animation.Hit -= OnHit;
        }

        private void OnDigProgressed(Vector2Int cell, float progress)
        {
            _dugBlock = _blocks.GetSprite((Vector3Int)cell);
            _dugOre = _ores.GetSprite((Vector3Int)cell);
        }

        // The last hit, also of a block dug with a single hit -> the block that vanishes at once looks broken apart
        private void OnBlockDug(Vector2Int cell, BlockType block)
        {
            ThrowChips(cell, Random.Range(_minBreakCount, _maxBreakCount + 1));
        }

        private void OnHit(Vector2Int cell)
        {
            ThrowChips(cell, Random.Range(_minCount, _maxCount + 1));
        }

        // The chips fly toward the middle of the body -> a block above the head throws them down, a block under the feet up
        private void ThrowChips(Vector2Int cell, int count)
        {
            Vector2 toMiner = ((Vector2)_movement.transform.position + BodyMiddle * Vector2.up - (cell + 0.5f * Vector2.one)).normalized;
            for (int i = 0; i < count; i++)
            {
                // Grains cover only a fifth of an ore sprite or less -> every other chip from them, starting with the first
                ThrowChip(cell, _dugOre != null && i % 2 == 0 ? _dugOre : _dugBlock, toMiner);
            }
        }

        // A chip starts at a random pixel of the sprite, in its colour
        private void ThrowChip(Vector2Int cell, Sprite sprite, Vector2 toMiner)
        {
            Vector2Int pixel;
            // Grass is see-through between the blades, an ore around its grains -> another pixel
            do
            {
                pixel = new Vector2Int(Random.Range(0, BlockPixels), Random.Range(0, BlockPixels));
            }
            while (PixelOf(sprite, pixel).a == 0f);
            var chip = new ParticleSystem.EmitParams
            {
                position = (Vector2)cell + ((Vector2)pixel + 0.5f * Vector2.one) / BlockPixels,
                velocity = Quaternion.Euler(0f, 0f, Random.Range(-_spread, _spread)) * toMiner * Random.Range(_minSpeed, _maxSpeed),
                startColor = PixelOf(sprite, pixel),
            };
            _debris.Emit(chip, 1);
        }

        private Color PixelOf(Sprite sprite, Vector2Int pixel)
        {
            if (!_pixels.TryGetValue(sprite, out Color[] pixels))
            {
                // The texture needs Read/Write in its import settings (assets.md 3)
                Rect rect = sprite.rect;
                pixels = sprite.texture.GetPixels((int)rect.x, (int)rect.y, (int)rect.width, (int)rect.height);
                _pixels.Add(sprite, pixels);
            }
            // GetPixels goes row by row from the bottom
            return pixels[pixel.y * BlockPixels + pixel.x];
        }
    }
}
