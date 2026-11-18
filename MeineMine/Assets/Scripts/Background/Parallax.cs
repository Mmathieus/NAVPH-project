using UnityEngine;

namespace MeineMine
{
    /// <summary>Moves a background layer after the camera, the camera passes it slower than the world</summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public class Parallax : MonoBehaviour
    {
        [SerializeField] private CameraFollow _camera;
        [Tooltip("Share of the camera movement by which the layer passes on the screen, the world passes by all of it")]
        [Range(0f, 1f)]
        [SerializeField] private float _scroll;

        // Blocks, the width of the sprite, the tiled layer repeats after it
        private float _period;

        private void Awake()
        {
            _period = GetComponent<SpriteRenderer>().sprite.bounds.size.x;
        }

        private void OnEnable()
        {
            _camera.Moved += OnMoved;
        }

        private void OnDisable()
        {
            _camera.Moved -= OnMoved;
        }

        private void OnMoved()
        {
            float cameraX = _camera.transform.position.x;
            // The layer follows the camera by the rest of its movement -> on the screen it passes by _scroll.
            // Repeat jumps back by a whole period, where the tiled layer looks the same -> it never runs out.
            // Only sideways: the bottom of the layer stays under the horizon, behind the grass.
            transform.position = new Vector3(
                cameraX - Mathf.Repeat(cameraX * _scroll, _period),
                transform.position.y,
                transform.position.z
            );
        }
    }
}
