using System;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Places supplies from the inventory into empty cells within reach, so far only the ladder</summary>
    public class MinerPlacing : MonoBehaviour
    {
        [SerializeField] private World _world;
        [SerializeField] private MinerMovement _movement;
        [Tooltip("Placing reaches as far as digging")]
        [SerializeField] private MinerDigging _digging;
        [SerializeField] private Inventory _inventory;
        [SerializeField] private SupplyType _ladder;

        private Reach _reach;
        private Vector2Int _target;
        // The target cannot take a ladder and it was already reported
        private bool _isRejected;

        /// <summary>The held key aims at a cell that cannot take a ladder, once until the target or the key changes</summary>
        public event Action ActionRejected;
        /// <summary>The held key finds the supply empty, once like ActionRejected, the HUD shows it instead of the cursor</summary>
        public event Action<SupplyType> SupplyRejected;
        public event Action<Vector2Int, SupplyType> SupplyPlaced;

        private void Start()
        {
            _reach = new Reach(_world, _digging.DigReach);
        }

        /// <summary>Called every frame while the player holds the ladder key, dragging the cursor places more</summary>
        public void PlaceLadder(Vector2Int cell)
        {
            if (cell != _target)
            {
                _target = cell;
                _isRejected = false;
            }
            // A ladder already there is nothing to do -> dragging along a ladder does not flash
            if (_world.IsInside(cell) && _world.HasLadder(cell))
            {
                return;
            }
            if (!CanPlaceLadder(cell))
            {
                Reject();
                return;
            }
            _inventory.Take(_ladder);
            _world.PlaceLadder(cell);
            SupplyPlaced?.Invoke(cell, _ladder);
        }

        /// <summary>Called every frame while the ladder key is up</summary>
        public void StopPlacing()
        {
            _isRejected = false;
        }

        private bool CanPlaceLadder(Vector2Int cell)
        {
            // Held during a fall, the key would place a ladder along the fall and the miner would catch it at once.
            // A ladder hangs on the back wall -> none in the sky above the surface.
            return _inventory.Has(_ladder) && !_movement.IsFalling && _world.IsInside(cell) && _reach.CanReachEmpty(_movement.Cell, cell);
        }

        private void Reject()
        {
            if (_isRejected)
            {
                return;
            }
            _isRejected = true;
            // An empty supply is the reason even when the cell is wrong too -> the HUD shows it, not the cursor
            if (_inventory.Has(_ladder))
            {
                ActionRejected?.Invoke();
            }
            else
            {
                SupplyRejected?.Invoke(_ladder);
            }
        }
    }
}
