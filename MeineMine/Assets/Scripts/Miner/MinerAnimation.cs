using System;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Plays the animations of the legs and the body with the owned pickaxe and turns the miner to its side</summary>
    public class MinerAnimation : MonoBehaviour
    {
        // Parameters of the Animator Controllers, an id is faster than the name every frame
        private static readonly int IsWalkingId = Animator.StringToHash("IsWalking");
        private static readonly int IsFallingId = Animator.StringToHash("IsFalling");
        private static readonly int IsClimbingId = Animator.StringToHash("IsClimbing");
        private static readonly int ClimbSpeedId = Animator.StringToHash("ClimbSpeed");
        private static readonly int IsDiggingId = Animator.StringToHash("IsDigging");

        [SerializeField] private World _world;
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

        private Vector3 _lastPosition;
        private bool _wasFalling;
        // The fall goes down at least 2 blocks, a drop of 1 block is a step down the stairs
        private bool _isLongFall;

        private void OnEnable()
        {
            _upgrades.UpgradeBought += OnUpgradeBought;
        }

        // After Update of every script -> the miner has already moved and dug in this frame
        private void LateUpdate()
        {
            bool hasFallStarted = _movement.IsFalling && !_wasFalling;
            _wasFalling = _movement.IsFalling;
            if (hasFallStarted)
            {
                // At the start of a fall the feet are still in the row above the hole.
                // A block or a ladder 2 rows under them catches the miner after 1 block.
                Vector2Int landing = _movement.Cell + 2 * Vector2Int.down;
                _isLongFall = _world.IsEmpty(landing) && !_world.HasLadder(landing);
            }
            // A step down shows the walk like a step up (game.md 10)
            bool isFalling = _movement.IsFalling && _isLongFall;
            // Against a wall the player holds a direction but the miner stays -> the legs stand
            bool isMoving = transform.position != _lastPosition;
            _lastPosition = transform.position;
            // On a ladder the miner climbs, also sideways
            bool isWalking = !isFalling && !_movement.IsClimbing && isMoving;
            // A miner hanging still holds the frame where it stopped
            float climbSpeed = isMoving ? 1f : 0f;
            _legs.SetBool(IsWalkingId, isWalking);
            _legs.SetBool(IsFallingId, isFalling);
            _legs.SetBool(IsClimbingId, _movement.IsClimbing);
            _legs.SetFloat(ClimbSpeedId, climbSpeed);
            _body.SetBool(IsWalkingId, isWalking);
            _body.SetBool(IsFallingId, isFalling);
            // From a ladder the body digs turned to the block, the legs keep climbing.
            // It stays turned while the dig button is held -> between two blocks it does not flip to the back and again.
            _body.SetBool(IsClimbingId, _movement.IsClimbing && !_digging.IsDigHeld);
            _body.SetFloat(ClimbSpeedId, climbSpeed);
            _body.SetBool(IsDiggingId, _digging.IsDigging);
            Face(FacingDirection(hasFallStarted));
        }

        private void OnDisable()
        {
            _upgrades.UpgradeBought -= OnUpgradeBought;
        }

        // The override controllers swap only the clips, the states and transitions stay (architecture.md §5).
        // A new controller starts the body in its default state -> only in the shop with time stopped, LateUpdate sets it right.
        private void OnUpgradeBought(UpgradeType upgrade)
        {
            if (upgrade == _pickaxe)
            {
                _body.runtimeAnimatorController = _pickaxeControllers[_upgrades.TierOf(_pickaxe) - 1];
            }
        }

        // -1 left, 1 right, 0 keeps the side, toward the block while digging, else where the player walks (game.md 10)
        private int FacingDirection(bool hasFallStarted)
        {
            if (_digging.IsDigging)
            {
                // A block straight above or below has no side
                return Math.Sign(_digging.Target.x - _movement.Cell.x);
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
