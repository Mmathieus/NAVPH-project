using UnityEngine;

namespace MeineMine
{
    /// <summary>Lights the building up while the miner stands in front of it, E then applies to it</summary>
    public class BuildingView : MonoBehaviour
    {
        [SerializeField] private Building _building;
        [SerializeField] private MinerMovement _movement;
        [Tooltip("The temporary building, it lights up instead of the outline from TODO E")]
        [SerializeField] private SpriteRenderer _sprite;
        [Tooltip("Temporary, lighter than the building")]
        [SerializeField] private Color _highlightColor = new Color32(0x85, 0x8D, 0x94, 0xFF);

        // The building as set in the scene, it turns back to it when the miner leaves
        private Color _color;

        private void Start()
        {
            _color = _sprite.color;
        }

        // The miner has already moved in this frame
        private void LateUpdate()
        {
            _sprite.color = _building.IsInFront(_movement.Cell) ? _highlightColor : _color;
        }
    }
}
