using UnityEngine;
using UnityEngine.InputSystem;

namespace MeineMine
{
    /// <summary>Turns E in front of a building into its command, at the warehouse unloading the basket</summary>
    public class Interaction : MonoBehaviour
    {
        [Tooltip("Miner/Interact, E")]
        [SerializeField] private InputActionReference _interact;
        [SerializeField] private MinerMovement _movement;
        [SerializeField] private Building _warehouseBuilding;
        [SerializeField] private Warehouse _warehouse;

        private void Update()
        {
            // One unloading per press, a held E does nothing more
            if (_interact.action.WasPressedThisFrame() && _warehouseBuilding.IsInFront(_movement.Cell))
            {
                _warehouse.UnloadBasket();
            }
        }
    }
}
