using UnityEngine;

namespace MeineMine
{
    /// <summary>Lets the wind carry the clouds along a loop around the camera, the camera passes them slower than the mountains</summary>
    public class Clouds : MonoBehaviour
    {
        [SerializeField] private CameraFollow _camera;
        [Tooltip("Clouds to move, their x in the scene spaces them on the loop, the wind and the camera move them all alike")]
        [SerializeField] private Transform[] _clouds;
        [Tooltip("Share of the camera movement by which the clouds pass on the screen, the world passes by all of it")]
        [Range(0f, 1f)]
        [SerializeField] private float _scroll = 0.08f;
        [Tooltip("Blocks per second the wind carries the clouds to the right")]
        [SerializeField] private float _windSpeed = 0.3125f;
        [Tooltip("Blocks, a cloud leaving the loop on the right comes back on the left, longer than the view and a cloud on each side")]
        [SerializeField] private float _loop = 100f;

        // Place of each cloud on the loop at the start, in blocks
        private float[] _starts;

        private void Awake()
        {
            _starts = new float[_clouds.Length];
            for (int i = 0; i < _clouds.Length; i++)
            {
                _starts[i] = _clouds[i].position.x;
            }
        }

        private void OnEnable()
        {
            _camera.Moved += OnMoved;
        }

        private void OnDisable()
        {
            _camera.Moved -= OnMoved;
        }

        // Moved comes every frame, even when the camera stands -> the wind carries the clouds all the time.
        // Unscaled time -> the wind blows on behind an open screen too, the background is not the game.
        private void OnMoved()
        {
            float cameraX = _camera.transform.position.x;
            for (int i = 0; i < _clouds.Length; i++)
            {
                // The wind carries the cloud along the loop, the camera passes it by _scroll of its movement
                float place = Mathf.Repeat(_starts[i] + _windSpeed * Time.unscaledTime - _scroll * cameraX, _loop);
                // The loop is centered on the camera -> a cloud jumps around it out of sight
                _clouds[i].position = new Vector3(cameraX - _loop / 2 + place, _clouds[i].position.y, _clouds[i].position.z);
            }
        }
    }
}
