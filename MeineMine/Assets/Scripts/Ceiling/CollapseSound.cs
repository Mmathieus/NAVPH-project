using UnityEngine;

namespace MeineMine
{
    /// <summary>Plays a collapse from the side where the ceiling fell, quieter the farther it is from the miner</summary>
    public class CollapseSound : Sound
    {
        [SerializeField] private Ceiling _ceiling;
        [Tooltip("A collapse is heard from where the miner stands")]
        [SerializeField] private MinerMovement _movement;
        [SerializeField] private AudioClip _clip;
        [Tooltip("Blocks from the miner, the sound gets quieter evenly up to them and is gone there, like the rumble of ScreenShake")]
        [SerializeField] private float _range = 30f;
        [Tooltip("How far to the side a collapse beside the miner sounds, 0 from the middle, 1 from one speaker only")]
        [Range(0f, 1f)]
        [SerializeField] private float _sidePan = 0.7f;

        private void OnEnable()
        {
            _ceiling.CeilingCollapsed += OnCeilingCollapsed;
        }

        private void OnDisable()
        {
            _ceiling.CeilingCollapsed -= OnCeilingCollapsed;
        }

        private void OnCeilingCollapsed(CrackingGroup group)
        {
            Vector2Int offset = group.NearestTo(_movement.Cell) - _movement.Cell;
            // Never 0, the cell of the miner is empty
            float distance = offset.magnitude;
            // Right above the miner the direction is 0 -> the middle, far along a tunnel nearly 1 -> the side
            Play(_clip, Mathf.Max(1f - distance / _range, 0f), _sidePan * offset.x / distance);
        }
    }
}
