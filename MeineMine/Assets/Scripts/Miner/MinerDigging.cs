using UnityEngine;

namespace MeineMine
{
    /// <summary>Digs out the block in the cell the player aims at</summary>
    public class MinerDigging : MonoBehaviour
    {
        [SerializeField] private World _world;

        /// <summary>Called every frame while the player holds the dig button</summary>
        public void Dig(Vector2Int cell)
        {
            // The cursor can rest on a dug cell, on the sky or past the world edge -> nothing to dig there
            if (!_world.IsInside(cell) || _world.IsEmpty(cell))
            {
                return;
            }
            _world.RemoveBlock(cell);
        }
    }
}
