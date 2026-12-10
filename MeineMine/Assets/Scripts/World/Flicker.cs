using UnityEngine;

namespace MeineMine
{
    /// <summary>Flicker of a torch or a lamp before the electric one, the same in the game and in the menu</summary>
    public static class Flicker
    {
        // Share of brightness a light loses at the deepest flicker
        private const float MaxLoss = 0.08f;
        // Higher flickers faster
        private const float Speed = 4f;

        /// <summary>Share of brightness a light loses at the time, each light reads its own row of the noise</summary>
        public static float LossAt(float time, float noiseRow)
        {
            return MaxLoss * Mathf.PerlinNoise(time * Speed, noiseRow);
        }
    }
}
