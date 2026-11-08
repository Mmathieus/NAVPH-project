using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace MeineMine
{
    /// <summary>Keeps the camera on the miner and stops it at the world edge</summary>
    [RequireComponent(typeof(PixelPerfectCamera))]
    public class CameraFollow : MonoBehaviour
    {
        [SerializeField] private World _world;
        [SerializeField] private Transform _miner;

        private PixelPerfectCamera _pixelPerfectCamera;

        private void Awake()
        {
            _pixelPerfectCamera = GetComponent<PixelPerfectCamera>();
        }

        private void LateUpdate()
        {
            // Crop Frame Windowbox shows exactly the reference resolution -> half of the view in blocks
            float halfWidth = _pixelPerfectCamera.refResolutionX * 0.5f / _pixelPerfectCamera.assetsPPU;
            float halfHeight = _pixelPerfectCamera.refResolutionY * 0.5f / _pixelPerfectCamera.assetsPPU;
            // Middle of the body, the miner is 2 blocks high
            Vector2 target = (Vector2)_miner.position + Vector2.up;
            // The view never reaches past the sides and the bottom of the world, above the surface is only sky.
            // The camera keeps its z, at z = 0 it would not see the world.
            transform.position = new Vector3(
                Mathf.Clamp(target.x, halfWidth, _world.Width - halfWidth),
                Mathf.Max(target.y, halfHeight),
                transform.position.z
            );
        }
    }
}
