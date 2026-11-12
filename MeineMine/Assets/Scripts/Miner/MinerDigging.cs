using System;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Digs out the block the player aims at, the harder the block the longer it takes</summary>
    public class MinerDigging : MonoBehaviour
    {
        [SerializeField] private World _world;
        [SerializeField] private MinerMovement _movement;
        [Tooltip("Blocks, from the middle of the miner to the middle of the block")]
        [SerializeField] private float _digReach = 3f;
        [Tooltip("Seconds per point of hardness, the dig time is the hardness of the block times this")]
        [SerializeField] private float _digTimePerHardness = 0.25f;

        private Reach _reach;
        private bool _isDigging;
        private Vector2Int _target;
        // Seconds the target has been dug since the last start
        private float _digTime;

        /// <summary>Progress from 0 to 1, falls to 0 when the digging stops before the block is dug</summary>
        public event Action<Vector2Int, float> DigProgressed;
        public event Action<Vector2Int, BlockType> BlockDug;

        private void Awake()
        {
            _reach = new Reach(_world, _digReach);
        }

        private void Update()
        {
            if (!_isDigging)
            {
                return;
            }
            // Out of reach, covered by rubble or no block at all -> the digging starts over
            if (!CanDig(_target))
            {
                ResetProgress();
                return;
            }
            BlockType block = _world.GetBlock(_target);
            float digDuration = block.Hardness * _digTimePerHardness;
            _digTime += Time.deltaTime;
            if (_digTime < digDuration)
            {
                DigProgressed?.Invoke(_target, _digTime / digDuration);
                return;
            }
            _digTime = 0f;
            _world.RemoveBlock(_target);
            BlockDug?.Invoke(_target, block);
        }

        /// <summary>Called every frame while the player holds the dig button, another cell starts from zero</summary>
        public void Dig(Vector2Int cell)
        {
            if (cell != _target)
            {
                ResetProgress();
                _target = cell;
            }
            _isDigging = true;
        }

        /// <summary>Called every frame while the dig button is up</summary>
        public void StopDigging()
        {
            ResetProgress();
            _isDigging = false;
        }

        private bool CanDig(Vector2Int cell)
        {
            // The cursor can rest past the world edge, on the sky or on a dug cell -> no block there.
            // The foundation under the buildings is the only block that cannot be dug.
            return _world.IsInside(cell)
                && !_world.IsEmpty(cell)
                && _world.GetBlock(cell).IsDiggable
                && _reach.CanReach(_movement.Cell, cell);
        }

        // A block dug only in part keeps no progress (GDD 3.1)
        private void ResetProgress()
        {
            // Only a started digging is reported -> no event every frame while the button is up
            if (_digTime > 0f)
            {
                _digTime = 0f;
                DigProgressed?.Invoke(_target, 0f);
            }
        }
    }
}
