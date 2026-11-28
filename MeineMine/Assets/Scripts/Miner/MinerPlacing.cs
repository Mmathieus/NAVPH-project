using System;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Places supplies from the inventory into empty cells within reach: the ladder, the support and the torch</summary>
    public class MinerPlacing : MonoBehaviour
    {
        [SerializeField] private World _world;
        [SerializeField] private MinerMovement _movement;
        [Tooltip("Placing reaches as far as digging")]
        [SerializeField] private MinerDigging _digging;
        [SerializeField] private Inventory _inventory;
        [SerializeField] private SupplyType _ladder;
        [SerializeField] private SupplyType _support;
        [SerializeField] private SupplyType _torch;
        [Tooltip("Blocks from the floor to the ceiling, a higher room takes no support, GDD chapter 4")]
        [SerializeField] private int _maxSupportHeight = 3;

        private Reach _reach;
        private Vector2Int _target;
        // The supply of the held key, another key aims anew
        private SupplyType _targetSupply;
        // The target cannot take the supply and it was already reported
        private bool _isRejected;

        /// <summary>The held key aims at a cell that cannot take its supply, an empty supply is rejected in the HUD instead</summary>
        public bool IsRejected => _isRejected && _inventory.Has(_targetSupply);
        /// <summary>The held key aims at a cell that cannot take its supply, once until the target or the key changes</summary>
        public event Action ActionRejected;
        public event Action<Vector2Int, SupplyType> SupplyPlaced;

        private void Start()
        {
            _reach = new Reach(_world, _digging.DigReach);
        }

        /// <summary>Called every frame while the player holds the ladder key, dragging the cursor places more</summary>
        public void PlaceLadder(Vector2Int cell)
        {
            Aim(cell, _ladder);
            // A ladder already there is nothing to do -> dragging along a ladder does not flash
            if (_world.HasLadder(cell))
            {
                return;
            }
            if (!CanPlaceLadder(cell))
            {
                Reject();
                return;
            }
            // The held key places on a cell rejected before, for example after a fall -> the rejection is over
            _isRejected = false;
            _inventory.Take(_ladder);
            _world.PlaceLadder(cell);
            SupplyPlaced?.Invoke(cell, _ladder);
        }

        /// <summary>Called on a click of the support button, a support fills the room from floor to ceiling</summary>
        public void PlaceSupport(Vector2Int cell)
        {
            Aim(cell, _support);
            if (!CanPlaceSupport(cell))
            {
                Reject();
                return;
            }
            Vector2Int bottom = BottomOf(cell);
            _inventory.Take(_support);
            _world.PlaceSupport(bottom, RoomHeightFrom(bottom));
            SupplyPlaced?.Invoke(bottom, _support);
        }

        /// <summary>Called on a press of the torch key, a new torch replaces the one in the cell</summary>
        public void PlaceTorch(Vector2Int cell)
        {
            Aim(cell, _torch);
            if (!CanPlaceTorch(cell))
            {
                Reject();
                return;
            }
            _inventory.Take(_torch);
            _world.PlaceTorch(cell);
            SupplyPlaced?.Invoke(cell, _torch);
        }

        /// <summary>Called every frame while the support button or torch key stays held, another cell ends the rejection</summary>
        public void KeepAiming(Vector2Int cell)
        {
            if (cell != _target)
            {
                _isRejected = false;
            }
        }

        /// <summary>Called every frame without a held ladder key, support button or torch key</summary>
        public void StopPlacing()
        {
            _isRejected = false;
        }

        // Another cell or another key is a new target, rejected anew
        private void Aim(Vector2Int cell, SupplyType supply)
        {
            if (cell != _target || supply != _targetSupply)
            {
                _target = cell;
                _targetSupply = supply;
                _isRejected = false;
            }
        }

        private bool CanPlaceLadder(Vector2Int cell)
        {
            // Held during a fall, the key would place a ladder along the fall and the miner would catch it at once.
            // A ladder hangs on the back wall -> none in the sky above the surface.
            return _inventory.Has(_ladder) && !_movement.IsFalling && _world.IsInside(cell) && _reach.CanReachEmpty(_movement.Cell, cell);
        }

        // The sky has no ceiling -> it is too high for a support, no check of its own
        private bool CanPlaceSupport(Vector2Int cell)
        {
            return _inventory.Has(_support)
                && !_world.HasSupport(cell)
                && _reach.CanReachEmpty(_movement.Cell, cell)
                && RoomHeightFrom(BottomOf(cell)) <= _maxSupportHeight;
        }

        // A torch hangs on the back wall like a ladder -> none in the sky above the surface
        private bool CanPlaceTorch(Vector2Int cell)
        {
            return _inventory.Has(_torch) && _world.IsInside(cell) && _reach.CanReachEmpty(_movement.Cell, cell);
        }

        // The lowest empty cell under the cell, the support stands on the floor under it
        private Vector2Int BottomOf(Vector2Int cell)
        {
            while (_world.IsEmpty(cell + Vector2Int.down))
            {
                cell += Vector2Int.down;
            }
            return cell;
        }

        // Empty cells from the bottom up to the ceiling, a room open to the sky has no ceiling and is higher than any support
        private int RoomHeightFrom(Vector2Int bottom)
        {
            int height = 0;
            for (Vector2Int cell = bottom; _world.IsEmpty(cell); cell += Vector2Int.up)
            {
                if (!_world.IsInside(cell))
                {
                    return int.MaxValue;
                }
                height++;
            }
            return height;
        }

        private void Reject()
        {
            if (_isRejected)
            {
                return;
            }
            _isRejected = true;
            // An empty supply is the reason even when the cell is wrong too -> the HUD shows it, not the cursor
            if (_inventory.Has(_targetSupply))
            {
                ActionRejected?.Invoke();
            }
            else
            {
                _inventory.Reject(_targetSupply);
            }
        }
    }
}
