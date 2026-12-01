using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace MeineMine
{
    /// <summary>Rumbles the camera at a collapse, weaker farther from the miner, and dips it at an injury like a landing</summary>
    [RequireComponent(typeof(PixelPerfectCamera))]
    public class ScreenShake : MonoBehaviour
    {
        [SerializeField] private Ceiling _ceiling;
        [SerializeField] private Health _health;
        [Tooltip("A collapse rumbles weaker the farther it is from the miner")]
        [SerializeField] private MinerMovement _movement;
        [Tooltip("Pixels of the game a collapse next to the miner rumbles the camera by")]
        [SerializeField] private float _rumblePixels = 3f;
        [Tooltip("Seconds the rumble of a collapse dies out in")]
        [SerializeField] private float _rumbleDuration = 0.6f;
        [Tooltip("Blocks from the miner, the rumble of a collapse gets weaker evenly up to them and is gone there")]
        [SerializeField] private float _rumbleRange = 30f;
        [Tooltip("Times a second the rumble jolts the camera in a new random direction")]
        [SerializeField] private float _rumbleFrequency = 20f;
        [Tooltip("Pixels of the game an injury of the whole health dips the camera by, a smaller one less")]
        [SerializeField] private float _dipPixels = 6f;
        [Tooltip("Pixels of the game the smallest injury dips the camera by")]
        [SerializeField] private float _smallestDipPixels = 4f;
        [Tooltip("Seconds the camera takes to dip down")]
        [SerializeField] private float _dipDownTime = 0.06f;
        [Tooltip("Seconds the camera takes to come back up after the dip")]
        [SerializeField] private float _dipReturnTime = 0.2f;

        private PixelPerfectCamera _pixelPerfectCamera;
        // Pixels of the game each shake started with and its unscaled start -> it plays on in the blackout after a fatal injury
        private float _rumbleStrength;
        private float _rumbleStart;
        private float _dipStrength;
        private float _dipStart;
        // Random jolts hold a direction until the next change -> the rumble does not depend on the frame rate
        private Vector2 _rumbleDirection;
        private float _nextDirectionTime;

        /// <summary>Blocks the camera is moved by in this frame, CameraFollow adds them after it follows the miner</summary>
        public Vector2 Offset { get; private set; }

        private void Awake()
        {
            _pixelPerfectCamera = GetComponent<PixelPerfectCamera>();
        }

        private void OnEnable()
        {
            _ceiling.CeilingCollapsed += OnCeilingCollapsed;
            _health.Damaged += OnDamaged;
        }

        // Every Update runs before every LateUpdate -> the offset is ready when CameraFollow moves the camera
        private void Update()
        {
            float rumble = RumbleStrength();
            float dip = DipDepth();
            // A collapse onto the miner starts both -> the stronger one shows, they do not add up.
            // The camera dips like the body at a landing, the world moves up in the picture.
            Vector2 pixels = rumble > dip ? RumbleOf(rumble) : Vector2.down * dip;
            Offset = pixels / _pixelPerfectCamera.assetsPPU;
        }

        private void OnDisable()
        {
            _ceiling.CeilingCollapsed -= OnCeilingCollapsed;
            _health.Damaged -= OnDamaged;
        }

        private void OnCeilingCollapsed(CrackingGroup group)
        {
            float strength = _rumblePixels * Mathf.Max(1f - DistanceToMiner(group) / _rumbleRange, 0f);
            // A weaker collapse does not cut short a stronger rumble that still runs
            if (strength > RumbleStrength())
            {
                _rumbleStrength = strength;
                _rumbleStart = Time.unscaledTime;
            }
        }

        // A fall dips more the more it hurts, a fall deeper than the whole health no more than the whole health
        private void OnDamaged(int points)
        {
            float strength = Mathf.Clamp(_dipPixels * points / _health.MaxPoints, _smallestDipPixels, _dipPixels);
            if (strength > DipDepth())
            {
                _dipStrength = strength;
                _dipStart = Time.unscaledTime;
            }
        }

        // Dies out evenly to 0 at the end of the duration
        private float RumbleStrength()
        {
            return _rumbleStrength * Mathf.Max(1f - (Time.unscaledTime - _rumbleStart) / _rumbleDuration, 0f);
        }

        // Pixels of the game the camera is down by now: smoothly down, then smoothly back, 0 once it is back
        private float DipDepth()
        {
            float elapsed = Time.unscaledTime - _dipStart;
            return elapsed < _dipDownTime
                ? _dipStrength * Mathf.SmoothStep(0f, 1f, elapsed / _dipDownTime)
                : _dipStrength * Mathf.SmoothStep(1f, 0f, (elapsed - _dipDownTime) / _dipReturnTime);
        }

        // Jolts like falling rocks, a smooth rumble felt like an earthquake (game.md §10)
        private Vector2 RumbleOf(float pixels)
        {
            if (Time.unscaledTime >= _nextDirectionTime)
            {
                _rumbleDirection = Random.insideUnitCircle;
                _nextDirectionTime = Time.unscaledTime + 1f / _rumbleFrequency;
            }
            return _rumbleDirection * pixels;
        }

        // Blocks from the feet of the miner to the nearest crushed block of the group
        private float DistanceToMiner(CrackingGroup group)
        {
            float distance = Mathf.Infinity;
            foreach (Vector2Int cell in group.Cells)
            {
                distance = Mathf.Min(distance, Vector2Int.Distance(cell, _movement.Cell));
            }
            return distance;
        }
    }
}
