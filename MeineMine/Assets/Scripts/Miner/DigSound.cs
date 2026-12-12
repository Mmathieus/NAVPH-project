using UnityEngine;

namespace MeineMine
{
    /// <summary>Plays the clip of the dug block at every hit of the pickaxe, each time a little higher or lower</summary>
    [RequireComponent(typeof(AudioSource))]
    public class DigSound : MonoBehaviour
    {
        [Tooltip("The hit that digs the block out is BlockDug")]
        [SerializeField] private MinerDigging _digging;
        [Tooltip("Its Hit comes at the hits before the one that digs the block out")]
        [SerializeField] private MinerAnimation _animation;
        [SerializeField] private World _world;
        [Tooltip("Share of the pitch, a hit sounds at most this much higher or lower, 0 plays every hit the same")]
        [Range(0f, 0.5f)]
        [SerializeField] private float _pitchSpread = 0.1f;

        private AudioSource _source;

        private void Awake()
        {
            _source = GetComponent<AudioSource>();
        }

        private void OnEnable()
        {
            _digging.BlockDug += OnBlockDug;
            _animation.Hit += OnHit;
        }

        private void OnDisable()
        {
            _digging.BlockDug -= OnBlockDug;
            _animation.Hit -= OnHit;
        }

        private void OnBlockDug(Vector2Int cell, BlockType block)
        {
            Play(cell, block);
        }

        private void OnHit(Vector2Int cell)
        {
            Play(cell, _world.GetBlock(cell));
        }

        // The rock of the layer stays known after the block is dug out
        private void Play(Vector2Int cell, BlockType block)
        {
            BlockType sounding = block.IsOre ? _world.GetRock(cell) : block;
            _source.pitch = Random.Range(1f - _pitchSpread, 1f + _pitchSpread);
            // Fast hits overlap, the end of the last one is not cut off
            _source.PlayOneShot(sounding.DigClip);
        }
    }
}
