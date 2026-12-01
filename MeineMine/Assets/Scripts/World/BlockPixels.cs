using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Pixels of block sprites, their colours read from the texture once for each sprite</summary>
    public class BlockPixels
    {
        // Pixels on a side of a block sprite
        private const int Size = 16;

        private readonly Dictionary<Sprite, Color[]> _colors = new Dictionary<Sprite, Color[]>();

        /// <summary>Middle of the pixel in blocks from the bottom left corner of its block</summary>
        public static Vector2 MiddleOf(Vector2Int pixel)
        {
            return ((Vector2)pixel + 0.5f * Vector2.one) / Size;
        }

        /// <summary>A random pixel that is not see-through: grass is see-through between the blades, an ore around its grains</summary>
        public Vector2Int RandomOpaque(Sprite sprite)
        {
            Vector2Int pixel;
            do
            {
                pixel = new Vector2Int(Random.Range(0, Size), Random.Range(0, Size));
            }
            while (ColorOf(sprite, pixel).a == 0f);
            return pixel;
        }

        public Color ColorOf(Sprite sprite, Vector2Int pixel)
        {
            if (!_colors.TryGetValue(sprite, out Color[] colors))
            {
                // The texture needs Read/Write in its import settings (assets.md 3)
                Rect rect = sprite.rect;
                colors = sprite.texture.GetPixels((int)rect.x, (int)rect.y, (int)rect.width, (int)rect.height);
                _colors.Add(sprite, colors);
            }
            // GetPixels goes row by row from the bottom
            return colors[pixel.y * Size + pixel.x];
        }
    }
}
