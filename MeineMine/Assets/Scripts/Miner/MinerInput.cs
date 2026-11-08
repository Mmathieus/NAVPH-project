using UnityEngine;
using UnityEngine.InputSystem;

namespace MeineMine
{
    /// <summary>Turns the keys of the player into commands for the miner</summary>
    public class MinerInput : MonoBehaviour
    {
        [Tooltip("Miner/Move, A and D walk")]
        [SerializeField] private InputActionReference _move;
        [SerializeField] private MinerMovement _movement;

        private void Update()
        {
            // Keys give x exactly -1, 0 or 1
            _movement.Walk(Mathf.RoundToInt(_move.action.ReadValue<Vector2>().x));
        }
    }
}
