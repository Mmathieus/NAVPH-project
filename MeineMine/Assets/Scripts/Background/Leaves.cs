using UnityEngine;

namespace MeineMine
{
    /// <summary>Moves the source of the leaves sideways with the camera, at the surface height the leaves never reach the mine</summary>
    public class Leaves : MonoBehaviour
    {
        [SerializeField] private CameraFollow _camera;

        private void OnEnable()
        {
            _camera.Moved += OnMoved;
        }

        private void OnDisable()
        {
            _camera.Moved -= OnMoved;
        }

        // Only sideways: under the camera the source would go down with it and the leaves would fly through the mine
        private void OnMoved()
        {
            transform.position = new Vector3(_camera.transform.position.x, transform.position.y, transform.position.z);
        }
    }
}
