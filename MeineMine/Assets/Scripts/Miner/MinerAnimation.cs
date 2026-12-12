using System;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Plays the animations of the legs and the body, times the swing to the digging and turns the miner to its side</summary>
    public class MinerAnimation : MonoBehaviour
    {
        /// <summary>Blocks, a fall at least this high shows the fall pose and lands with a sound</summary>
        public const int LongFallHeight = 2;
        // Part of the swing before the pickaxe hits, set by the clips: their hit frame starts at sample 13 of 21
        private const float HitFraction = 13f / 21f;

        // Parameters of the Animator Controllers, an id is faster than the name every frame
        private static readonly int IsWalkingId = Animator.StringToHash("IsWalking");
        private static readonly int IsFallingId = Animator.StringToHash("IsFalling");
        private static readonly int IsClimbingId = Animator.StringToHash("IsClimbing");
        private static readonly int IsClimbingSidewaysId = Animator.StringToHash("IsClimbingSideways");
        private static readonly int ClimbSpeedId = Animator.StringToHash("ClimbSpeed");
        private static readonly int IsDiggingId = Animator.StringToHash("IsDigging");
        private static readonly int SwingProgressId = Animator.StringToHash("SwingProgress");
        private static readonly int SwingHeightId = Animator.StringToHash("SwingHeight");

        [SerializeField] private MinerMovement _movement;
        [SerializeField] private MinerDigging _digging;
        [SerializeField] private Animator _legs;
        [SerializeField] private Animator _body;
        [SerializeField] private SpriteRenderer _legsRenderer;
        [SerializeField] private SpriteRenderer _bodyRenderer;
        [SerializeField] private Upgrades _upgrades;
        [Tooltip("The pickaxe upgrade, its owned tier picks the controller of the body")]
        [SerializeField] private UpgradeType _pickaxe;
        [Tooltip("Controller of the body for each pickaxe tier from 1: MinerBody, then MinerBodyPickaxe2 to 4")]
        [SerializeField] private RuntimeAnimatorController[] _pickaxeControllers;
        [Tooltip("Seconds the walk plays at least once it starts, a short tap of A or D still shows a step")]
        [SerializeField] private float _minWalkDuration = 0.16f;
        [Tooltip("Seconds of a swing at the natural tempo, a long dig gets as many swings as fit")]
        [SerializeField] private float _swingDuration = 0.4f;
        [Tooltip("Seconds of the fastest swing, a block dug sooner is gone a moment before the hit")]
        [SerializeField] private float _minSwingDuration = 0.15f;

        private bool _wasFalling;
        // The fall goes down at least LongFallHeight -> the legs show the fall pose
        private bool _isLongFall;
        // A drop of 1 block right after a step over an edge, the walk goes on through it like a step up
        private bool _isStepDown;
        // The walk the sprites show, it may go on a moment after the miner stops
        private bool _isWalking;
        // Seconds since the shown walk started
        private float _walkTime;
        // The last move on a ladder went sideways, a miner hanging still keeps it
        private bool _isClimbingSideways;
        private bool _isSwinging;
        // Seconds since the swing started and seconds planned for it
        private float _swingTime;
        private float _plannedSwingDuration;
        // The block the swing started at, its side and its height -> a swing never turns halfway
        private Vector2Int _swingTarget;
        private int _swingDirection;
        private float _swingHeight;
        // A block was dug during this swing -> the swing plays out
        private bool _hasDugInSwing;
        // A block dug within a single frame is never seen digging, its swing starts from the event
        private bool _wasBlockDug;
        // A swing started since the dig button was pressed -> a click that digs nothing does not turn the body from the ladder
        private bool _isTurnedToDig;

        /// <summary>The pickaxe hits the block being dug, once a swing, the hit that digs the block out is BlockDug</summary>
        public event Action<Vector2Int> Hit;

        private void OnEnable()
        {
            _upgrades.UpgradeBought += OnUpgradeBought;
            _digging.BlockDug += OnBlockDug;
            _movement.WokeUp += OnWokeUp;
        }

        // After Update of every script -> the miner has already moved and dug in this frame
        private void LateUpdate()
        {
            bool hasFallStarted = _movement.IsFalling && !_wasFalling;
            bool hasFallEnded = !_movement.IsFalling && _wasFalling;
            _wasFalling = _movement.IsFalling;
            if (hasFallStarted)
            {
                // At the start of a fall the feet are still in the row above the hole
                _isLongFall = _movement.Cell.y - _movement.LandingCell.y >= LongFallHeight;
                // The step over the edge is in the same frame as the start of the fall.
                // A miner standing still drops with the legs standing, also against a wall with A or D held.
                _isStepDown = !_isLongFall && _movement.LastMove.x != 0f;
            }
            bool isFalling = _movement.IsFalling && _isLongFall;
            // Only a step down shows the walk, also as it lands.
            // Any other fall ends standing, its last move down is no step.
            bool isFallWithoutStep = (_movement.IsFalling || hasFallEnded) && !_isStepDown;
            // Against a wall the player holds a direction but the miner stays -> the legs stand
            Vector2 movement = _movement.LastMove;
            bool isMoving = movement != Vector2.zero;
            // On a ladder the miner climbs, also sideways.
            // A tap moves the miner only for a moment -> the walk plays on until it shows a step.
            bool isWalking = !isFallWithoutStep && !_movement.IsClimbing && (isMoving || _isWalking && _walkTime < _minWalkDuration);
            _walkTime = isWalking && _isWalking ? _walkTime + Time.deltaTime : 0f;
            _isWalking = isWalking;
            // A miner hanging still holds the frame where it stopped
            float climbSpeed = isMoving ? 1f : 0f;
            if (!_movement.IsClimbing)
            {
                _isClimbingSideways = false;
            }
            else if (isMoving)
            {
                // Sideways the height stays the same, up and down the ladder the body may also slide into the middle of the column
                _isClimbingSideways = movement.y == 0f;
            }
            _legs.SetBool(IsWalkingId, isWalking);
            _legs.SetBool(IsFallingId, isFalling);
            _legs.SetBool(IsClimbingId, _movement.IsClimbing);
            _legs.SetBool(IsClimbingSidewaysId, _isClimbingSideways);
            _legs.SetFloat(ClimbSpeedId, climbSpeed);
            UpdateSwing();
            _body.SetBool(IsWalkingId, isWalking);
            _body.SetBool(IsFallingId, isFalling);
            // From a ladder the body digs turned to the block, the legs keep climbing.
            // It stays turned while the dig button is held -> between two blocks it does not flip to the back and again.
            _body.SetBool(IsClimbingId, _movement.IsClimbing && !_isTurnedToDig);
            _body.SetBool(IsClimbingSidewaysId, _isClimbingSideways && !_isTurnedToDig);
            _body.SetFloat(ClimbSpeedId, climbSpeed);
            // The body stays in Dig until the swing ends, also after the digging stops
            _body.SetBool(IsDiggingId, _isSwinging);
            // Dig shows the frame of this point in the swing, its Motion Time is SwingProgress
            _body.SetFloat(SwingProgressId, _isSwinging ? _swingTime / _plannedSwingDuration : 0f);
            // The blend tree in Dig picks the swing of this height
            _body.SetFloat(SwingHeightId, _swingHeight);
            Face(FacingDirection(hasFallStarted));
        }

        private void OnDisable()
        {
            _upgrades.UpgradeBought -= OnUpgradeBought;
            _digging.BlockDug -= OnBlockDug;
            _movement.WokeUp -= OnWokeUp;
        }

        // The override controllers swap only the clips, the states and transitions stay.
        // A new controller starts the body in its default state -> only in the shop with time stopped, LateUpdate sets it right.
        private void OnUpgradeBought(UpgradeType upgrade)
        {
            if (upgrade == _pickaxe)
            {
                _body.runtimeAnimatorController = _pickaxeControllers[_upgrades.TierOf(_pickaxe) - 1];
            }
        }

        private void OnBlockDug(Vector2Int cell, BlockType block)
        {
            _wasBlockDug = true;
        }

        // The miner stands at the warehouse like at the start of the game.
        // A step or a swing from before the accident would play on once the game runs again.
        private void OnWokeUp()
        {
            _isWalking = false;
            _isSwinging = false;
        }

        // While the digging goes on, the next swing follows at once, without Idle
        private void UpdateSwing()
        {
            if (_isSwinging)
            {
                float hitTime = HitFraction * _plannedSwingDuration;
                bool isBeforeHit = _swingTime < hitTime;
                _swingTime += Time.deltaTime;
                // Only into the block of the swing while it is dug, a hit into the air or into a dug out block throws nothing
                if (isBeforeHit && _swingTime >= hitTime && _digging.IsDigging && _digging.Target == _swingTarget)
                {
                    Hit?.Invoke(_swingTarget);
                }
                _hasDugInSwing |= _wasBlockDug;
                _isSwinging = _swingTime < _plannedSwingDuration && !IsSwingCut();
            }
            if (!_isSwinging && (_digging.IsDigging || _wasBlockDug))
            {
                _isSwinging = true;
                _swingTime = 0f;
                // Without digging the swing starts for a block dug within a single frame -> no time left, the swing plays out
                _hasDugInSwing = !_digging.IsDigging;
                _plannedSwingDuration = SwingDurationFor(_digging.IsDigging ? _digging.RemainingDigTime : 0f);
                _swingTarget = _digging.Target;
                _swingDirection = Math.Sign(_swingTarget.x - _movement.Cell.x);
                _swingHeight = SwingHeightFor(_swingTarget);
            }
            _wasBlockDug = false;
            // Only a release turns the body back to the ladder
            _isTurnedToDig = _digging.IsDigHeld && (_isTurnedToDig || _isSwinging);
        }

        // A released button stops the swing at once, another block starts its own swing.
        // A missed block keeps it while the button is held -> it plays out as a hit into the air, without Idle in between.
        // After a dug block the swing plays out, nothing on the screen jumps.
        // A new block cuts it once the hit has shown as long as in the fastest swing -> the tempo stays the same from block to block.
        // A block dug sooner than the fastest swing thus never cuts it before its hit.
        private bool IsSwingCut()
        {
            bool isNewBlock = _digging.IsDigging && _digging.Target != _swingTarget;
            if (!_hasDugInSwing)
            {
                return !_digging.IsDigHeld || isNewBlock;
            }
            return isNewBlock && _swingTime >= HitFraction * _plannedSwingDuration + (1f - HitFraction) * _minSwingDuration;
        }

        // Every swing is planned on the rest of the dig -> the last hit lands when the block is dug.
        // The first hit comes after the hit fraction of the swing, every next one a whole swing later.
        private float SwingDurationFor(float remainingDigTime)
        {
            int hits = Mathf.Max(1, Mathf.RoundToInt(remainingDigTime / _swingDuration + 1f - HitFraction));
            return Mathf.Max(_minSwingDuration, remainingDigTime / (hits - 1 + HitFraction));
        }

        // -1 down, 0 to the side, 1 up, picked by the row of the block.
        // Over the head the swing goes up, in the row of the head or the feet to the side, under the feet down.
        private float SwingHeightFor(Vector2Int target)
        {
            int rowsAboveFeet = target.y - _movement.Cell.y;
            if (rowsAboveFeet > 1)
            {
                return 1f;
            }
            return rowsAboveFeet < 0 ? -1f : 0f;
        }

        // -1 left, 1 right, 0 keeps the side, toward the block while swinging, else where the player walks
        private int FacingDirection(bool hasFallStarted)
        {
            if (_isSwinging)
            {
                // A block straight above or below has no side
                return _swingDirection;
            }
            // On a ladder the sprites show the back, the miner turns once it steps off sideways
            if (_movement.IsClimbing)
            {
                return 0;
            }
            // A and D do nothing in a fall, but the step over an edge that starts it is in the same frame
            return _movement.IsFalling && !hasFallStarted ? 0 : _movement.WalkDirection;
        }

        private void Face(int direction)
        {
            if (direction == 0)
            {
                return;
            }
            // The sprites face right, flipped they face left
            _legsRenderer.flipX = direction < 0;
            _bodyRenderer.flipX = direction < 0;
        }
    }
}
