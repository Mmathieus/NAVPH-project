using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Enlarges the UI by the same whole multiple as the game image, a UI pixel is a game pixel</summary>
    [RequireComponent(typeof(CanvasScaler))]
    public class PixelPerfectCanvas : MonoBehaviour
    {
        [Tooltip("Camera of the scene, its multiple of the game image enlarges the UI")]
        [SerializeField] private PixelPerfectCamera _camera;

        private CanvasScaler _scaler;

        private void Awake()
        {
            _scaler = GetComponent<CanvasScaler>();
        }

        private void Start()
        {
            // Start comes before the first Update of the scaler -> the first frame already has the right size
            _scaler.scaleFactor = _camera.pixelRatio;
        }

        private void LateUpdate()
        {
            // Another resolution or fullscreen changes the multiple, the scaler applies it in its next Update
            _scaler.scaleFactor = _camera.pixelRatio;
        }
    }
}
