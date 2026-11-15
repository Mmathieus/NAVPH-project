using UnityEngine;
using UnityEngine.InputSystem;

namespace MeineMine
{
    /// <summary>Turns E in front of a building into its command, unloading the basket or opening and closing its screen</summary>
    public class Interaction : MonoBehaviour
    {
        [Tooltip("Miner/Interact, E")]
        [SerializeField] private InputActionReference _interact;
        [SerializeField] private MinerMovement _movement;
        [SerializeField] private Building _warehouseBuilding;
        [SerializeField] private Warehouse _warehouse;
        [SerializeField] private Building _contractBoardBuilding;
        [SerializeField] private Screens _screens;
        [Tooltip("Opened by E in front of the contract board")]
        [SerializeField] private GameObject _contractBoardScreen;
        [SerializeField] private Building _shopBuilding;
        [Tooltip("Opened by E in front of the shop")]
        [SerializeField] private GameObject _shopScreen;

        private void Update()
        {
            // One use per press, a held E does nothing more
            if (!_interact.action.WasPressedThisFrame())
            {
                return;
            }
            // E closes the screen it opened, a screen opened otherwise keeps E off
            if (_screens.IsOpen)
            {
                _screens.Close();
            }
            else if (_warehouseBuilding.IsInFront(_movement.Cell))
            {
                _warehouse.UnloadBasket();
            }
            else if (_contractBoardBuilding.IsInFront(_movement.Cell))
            {
                OpenScreen(_contractBoardScreen);
            }
            else if (_shopBuilding.IsInFront(_movement.Cell))
            {
                OpenScreen(_shopScreen);
            }
        }

        private void OpenScreen(GameObject screen)
        {
            _screens.Open(screen);
            // An open screen turns off the controls of the game, E stays on to close it
            _interact.action.Enable();
        }
    }
}
