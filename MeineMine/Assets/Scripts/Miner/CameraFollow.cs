using System;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace MeineMine
{
    /// <summary>Smoothly follows the miner with the camera and stops it a margin past the world edge</summary>
    [RequireComponent(typeof(PixelPerfectCamera), typeof(ScreenShake))]
    public class CameraFollow : MonoBehaviour
    {
        [SerializeField] private World _world;
        [SerializeField] private MinerMovement _movement;
        [Tooltip("Seconds, about how long the camera takes to catch up with the miner, 0 follows at once")]
        [SerializeField] private float _smoothTime = 0.2f;
        [Tooltip("Blocks the view goes past the sides of the world, with fewer the HUD covers the miner at the edge")]
        [SerializeField] private int _sideMargin = 8;
        [Tooltip("Blocks the view goes under the bottom of the world")]
        [SerializeField] private int _bottomMargin = 2;

        private PixelPerfectCamera _pixelPerfectCamera;
        private ScreenShake _shake;
        // Where the camera follows the miner, the shake is added only to the transform -> the follow does not carry it on
        private Vector2 _followedPosition;
        // Blocks per second, SmoothDamp keeps it from frame to frame
        private Vector2 _velocity;
        // False before the first frame and after a wake-up -> the camera jumps onto the miner
        private bool _isFollowing;

        /// <summary>The world view and the lighting draw the margin too -> they read it here and the number is in one place</summary>
        public int SideMargin => _sideMargin;
        /// <summary>Read by the world view and the lighting like SideMargin</summary>
        public int BottomMargin => _bottomMargin;

        /// <summary>The background moves after it in the same frame, in its own LateUpdate it could run before the camera</summary>
        public event Action Moved;

        private void Awake()
        {
            _pixelPerfectCamera = GetComponent<PixelPerfectCamera>();
            _shake = GetComponent<ScreenShake>();
        }

        private void OnEnable()
        {
            _movement.WokeUp += OnWokeUp;
        }

        private void LateUpdate()
        {
            // Crop Frame Windowbox shows exactly the reference resolution -> half of the view in blocks
            float halfWidth = _pixelPerfectCamera.refResolutionX * 0.5f / _pixelPerfectCamera.assetsPPU;
            float halfHeight = _pixelPerfectCamera.refResolutionY * 0.5f / _pixelPerfectCamera.assetsPPU;
            // Middle of the body, the miner is 2 blocks high
            Vector2 target = (Vector2)_movement.transform.position + Vector2.up;
            // The view stops a margin past the sides and the bottom of the world, above the surface is only sky
            target = new Vector2(
                Mathf.Clamp(target.x, halfWidth - _sideMargin, _world.Width + _sideMargin - halfWidth),
                Mathf.Max(target.y, halfHeight - _bottomMargin)
            );
            // The first frame jumps straight onto the miner -> the game does not start with the camera flying in.
            // Unscaled time -> behind an open screen the camera settles on the miner and does not catch up after it closes.
            _followedPosition = _isFollowing
                ? Vector2.SmoothDamp(_followedPosition, target, ref _velocity, _smoothTime, Mathf.Infinity, Time.unscaledDeltaTime)
                : target;
            _isFollowing = true;
            // The camera keeps its z, at z = 0 it would not see the world
            transform.position = new Vector3(_followedPosition.x, _followedPosition.y, transform.position.z) + (Vector3)_shake.Offset;
            Moved?.Invoke();
        }

        private void OnDisable()
        {
            _movement.WokeUp -= OnWokeUp;
        }

        // Flying up the whole shaft would show the way the miner never went
        private void OnWokeUp()
        {
            _isFollowing = false;
        }
    }
}
