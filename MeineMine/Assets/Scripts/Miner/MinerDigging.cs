using UnityEngine;

namespace MeineMine
{
    /// <summary>Digs out the block in the cell the player aims at</summary>
    public class MinerDigging : MonoBehaviour
    {
        [SerializeField] private World _world;
        [SerializeField] private MinerMovement _movement;
        [Tooltip("Blocks, from the middle of the miner to the middle of the block")]
        [SerializeField] private float _digReach = 3f;

        private Reach _reach;

        private void Awake()
        {
            _reach = new Reach(_world, _digReach);
        }

        /// <summary>Called every frame while the player holds the dig button</summary>
        public void Dig(Vector2Int cell)
        {
            if (!CanDig(cell))
            {
                return;
            }
            _world.RemoveBlock(cell);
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
    }
}
