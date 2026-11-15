using UnityEngine;

namespace MeineMine
{
    /// <summary>Shows the highlight around the building while the miner stands in front of it, E then applies to it</summary>
    public class BuildingView : MonoBehaviour
    {
        [SerializeField] private Building _building;
        [SerializeField] private MinerMovement _movement;
        [Tooltip("Second frame of the building sheet, a light ring around the building")]
        [SerializeField] private SpriteRenderer _highlight;

        // The miner has already moved in this frame
        private void LateUpdate()
        {
            _highlight.enabled = _building.IsInFront(_movement.Cell);
        }
    }
}
