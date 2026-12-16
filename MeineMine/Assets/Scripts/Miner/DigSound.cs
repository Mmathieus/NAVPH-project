using UnityEngine;

namespace MeineMine
{
    /// <summary>Plays the clip of the dug block at every hit of the pickaxe</summary>
    public class DigSound : Sound
    {
        [SerializeField] private MinerDigging _digging;
        [SerializeField] private MinerAnimation _animation;
        [SerializeField] private World _world;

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
            PlayHit(cell, block);
        }

        private void OnHit(Vector2Int cell)
        {
            PlayHit(cell, _world.GetBlock(cell));
        }

        // An ore sounds like the rock of its layer, the rock stays known after the block is dug out
        private void PlayHit(Vector2Int cell, BlockType block)
        {
            BlockType sounding = block.IsOre ? _world.GetRock(cell) : block;
            Play(sounding.DigClip);
        }
    }
}
