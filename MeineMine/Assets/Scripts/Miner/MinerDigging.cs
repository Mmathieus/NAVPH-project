using System;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Digs out the block the player aims at into the basket, the harder the block the longer it takes</summary>
    public class MinerDigging : MonoBehaviour
    {
        [SerializeField] private World _world;
        [SerializeField] private MinerMovement _movement;
        [SerializeField] private Basket _basket;
        [SerializeField] private Upgrades _upgrades;
        [Tooltip("A block the foundation needs to hold cannot be dug")]
        [SerializeField] private Ceiling _ceiling;
        [Tooltip("The pickaxe upgrade, its owned tier sets the seconds per point of hardness")]
        [SerializeField] private UpgradeType _pickaxe;
        [Tooltip("Blocks, from the middle of the miner to the middle of the block")]
        [SerializeField] private float _digReach = 3f;

        private Reach _reach;
        private bool _isDigHeld;
        private Vector2Int _target;
        // Seconds the target has been dug since the last start and seconds it takes to dig
        private float _digTime;
        private float _digDuration;
        // The target is a block that cannot be dug and it was already reported
        private bool _isRejected;

        /// <summary>The target is being dug, a target that cannot be dug never starts</summary>
        public bool IsDigging => _digTime > 0f;
        /// <summary>The player holds the dig button, also over a cell with nothing to dig</summary>
        public bool IsDigHeld => _isDigHeld;
        public Vector2Int Target => _target;
        /// <summary>Seconds until the target is dug, only while IsDigging</summary>
        public float RemainingDigTime => _digDuration - _digTime;
        public float DigReach => _digReach;
        /// <summary>The held button aims at a block that cannot be dug, ends on another target, on release or once it can be dug</summary>
        public bool IsRejected => _isRejected;
        /// <summary>Progress from 0 to 1, the 1 comes before BlockDug, falls to 0 when the digging stops before the block is dug</summary>
        public event Action<Vector2Int, float> DigProgressed;
        public event Action<Vector2Int, BlockType> BlockDug;
        /// <summary>The held button aims at a block that cannot be dug, once until the target or the button changes</summary>
        public event Action ActionRejected;

        private void Awake()
        {
            _reach = new Reach(_world, _digReach);
        }

        private void OnEnable()
        {
            _world.CellChanged += OnCellChanged;
        }

        private void Update()
        {
            if (!_isDigHeld)
            {
                return;
            }
            // Out of reach, covered by rubble, wedged by a support, needed by the foundation, past the edge, no block or a full basket.
            // The digging then starts over.
            if (!CanDig(_target))
            {
                ResetProgress();
                Reject();
                return;
            }
            // A block that can be dug again is rejected anew when it goes out of reach
            _isRejected = false;
            BlockType block = _world.GetBlock(_target);
            _digDuration = block.Hardness * _upgrades.ValueOf(_pickaxe);
            _digTime += Time.deltaTime;
            // 1 in the frame the block is dug, still before it is gone -> a view sees every dug block on the Tilemaps
            DigProgressed?.Invoke(_target, Mathf.Min(_digTime / _digDuration, 1f));
            if (_digTime < _digDuration)
            {
                return;
            }
            _digTime = 0f;
            _world.RemoveBlock(_target);
            _basket.Add(block);
            BlockDug?.Invoke(_target, block);
        }

        private void OnDisable()
        {
            _world.CellChanged -= OnCellChanged;
        }

        /// <summary>Called every frame while the player holds the dig button, another cell starts from zero</summary>
        public void Dig(Vector2Int cell)
        {
            if (cell != _target)
            {
                ResetProgress();
                _target = cell;
                _isRejected = false;
            }
            _isDigHeld = true;
        }

        /// <summary>Called every frame while the dig button is up</summary>
        public void StopDigging()
        {
            ResetProgress();
            _isDigHeld = false;
            _isRejected = false;
        }

        // A collapse crushes the block being dug into rubble -> a new block, its digging starts over (GDD 3.3).
        // The block dug out in Update has no progress left by then.
        private void OnCellChanged(Vector2Int cell)
        {
            if (cell == _target)
            {
                ResetProgress();
            }
        }

        private bool CanDig(Vector2Int cell)
        {
            // The rock past the world edge only looks like blocks.
            // The foundation under the buildings cannot be dug.
            // A support is wedged into the blocks under and above it -> held digging would not lose it by mistake.
            // A full basket takes no more pieces.
            // The foundation never falls -> a block it needs to hold stays until a support takes over, the costliest check last.
            return _world.IsInside(cell)
                && !_world.IsEmpty(cell)
                && _world.GetBlock(cell).IsDiggable
                && !_world.HasSupport(cell + Vector2Int.up)
                && !_world.HasSupport(cell + Vector2Int.down)
                && !_basket.IsFull
                && _reach.CanReach(_movement.Cell, cell)
                && _ceiling.HoldsFoundationWithout(cell);
        }

        // A block of the world or the rock past its edge, under the surface -> the sky and a dug cell are not solid
        private bool IsSolid(Vector2Int cell)
        {
            return cell.y < _world.Height && !_world.IsEmpty(cell);
        }

        // Nothing to dig is no rejected action -> dragging the cursor over a dug tunnel does not flash.
        // The rock past the world edge looks like blocks -> it is rejected like a block that cannot be dug.
        private void Reject()
        {
            if (_isRejected || !IsSolid(_target))
            {
                return;
            }
            _isRejected = true;
            ActionRejected?.Invoke();
        }

        // A block dug only in part keeps no progress (GDD 3.3)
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
