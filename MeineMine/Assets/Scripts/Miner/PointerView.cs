using System;
using System.Runtime.InteropServices;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering.Universal;

namespace MeineMine
{
    /// <summary>Replaces the Windows arrow with the pixel pointer, enlarged by the same whole multiple as the game image</summary>
    [RequireComponent(typeof(PixelPerfectCamera))]
    public class PointerView : MonoBehaviour
    {
        [Tooltip("White pointer with Read/Write enabled, the tip is its top left pixel")]
        [SerializeField] private Texture2D _pointer;

        private PixelPerfectCamera _pixelPerfectCamera;
        // Enlarged copy of the pointer
        private Texture2D _enlarged;
        // Multiple the copy is enlarged by, 0 before the first frame
        private int _scale;
        // Size of the window in pixels in the last frame
        private Vector2Int _windowSize;

        private void Awake()
        {
            _pixelPerfectCamera = GetComponent<PixelPerfectCamera>();
            // Cursor.SetCursor wants RGBA32 without mipmaps when the texture comes from code
            _enlarged = new Texture2D(1, 1, TextureFormat.RGBA32, false);
            // A texture made by code filters bilinearly -> the pointer blurs whenever Unity scales or shifts it
            _enlarged.filterMode = FilterMode.Point;
            _windowSize = new Vector2Int(Screen.width, Screen.height);
        }

        private void LateUpdate()
        {
            // Another resolution or fullscreen changes the multiple of the game image
            if (_pixelPerfectCamera.pixelRatio != _scale)
            {
                _scale = _pixelPerfectCamera.pixelRatio;
                Enlarge();
                // Unity draws the pointer with the game image -> it moves together with the cursor frame
                Cursor.SetCursor(_enlarged, Vector2.zero, CursorMode.ForceSoftware);
            }
            var windowSize = new Vector2Int(Screen.width, Screen.height);
            if (windowSize != _windowSize)
            {
                _windowSize = windowSize;
                // In the editor the game is a panel of the editor window -> Windows would give the cursor in the wrong window
                if (!Application.isEditor)
                {
                    MoveToSystemCursor();
                }
            }
        }

        private void OnDestroy()
        {
            // A texture made by code stays in memory until destroyed, even after the scene is gone
            Destroy(_enlarged);
        }

        // Fills the copy with the pointer, each pixel as a square of the scale
        private void Enlarge()
        {
            _enlarged.Reinitialize(_pointer.width * _scale, _pointer.height * _scale);
            Color32[] source = _pointer.GetPixels32();
            var pixels = new Color32[_enlarged.width * _enlarged.height];
            for (int y = 0; y < _enlarged.height; y++)
            {
                for (int x = 0; x < _enlarged.width; x++)
                {
                    pixels[y * _enlarged.width + x] = source[y / _scale * _pointer.width + x / _scale];
                }
            }
            _enlarged.SetPixels32(pixels);
            _enlarged.Apply();
        }

        // Windows sends no mouse move when the window changes size -> Unity would draw the pointer at its old pixel of the window
        private static void MoveToSystemCursor()
        {
            GetCursorPos(out Vector2Int cursor);
            // Fails without an active game window -> the pointer waits for the next mouse move
            if (ScreenToClient(GetActiveWindow(), ref cursor))
            {
                // Windows counts from the top left corner of the window, Unity from the bottom left
                Mouse.current.WarpCursorPosition(new Vector2(cursor.x, Screen.height - cursor.y));
            }
        }

        // Functions of Windows, its POINT is two ints like Vector2Int
        [DllImport("user32.dll")]
        private static extern bool GetCursorPos(out Vector2Int point);

        [DllImport("user32.dll")]
        private static extern bool ScreenToClient(IntPtr window, ref Vector2Int point);

        [DllImport("user32.dll")]
        private static extern IntPtr GetActiveWindow();
    }
}
