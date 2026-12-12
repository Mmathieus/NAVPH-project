using UnityEngine;

namespace MeineMine
{
    /// <summary>A sound from a place in the mine, heard from its side and quieter the farther it is from the miner</summary>
    public abstract class DistantSound : Sound
    {
        [Tooltip("The sound is heard from where the miner stands")]
        [SerializeField] private MinerMovement _movement;
        [Tooltip("Blocks from the miner, the sound gets quieter evenly up to them and is gone there")]
        [SerializeField] private float _range = 30f;
        [Tooltip("How far to the side a sound beside the miner is, 0 from the middle, 1 from one speaker only")]
        [Range(0f, 1f)]
        [SerializeField] private float _sidePan = 0.7f;

        public float Range => _range;
        protected Vector2Int MinerCell => _movement.Cell;

        protected void PlayFrom(AudioClip clip, Vector2Int cell)
        {
            Vector2Int offset = cell - MinerCell;
            // Never 0, a block or rubble that sounds is never in the cell of the miner
            float distance = offset.magnitude;
            // Right above the miner the direction is 0 -> the middle, far along a tunnel nearly 1 -> the side
            Play(clip, Mathf.Max(1f - distance / _range, 0f), _sidePan * offset.x / distance);
        }
    }
}
