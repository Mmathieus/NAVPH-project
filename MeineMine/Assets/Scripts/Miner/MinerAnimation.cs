using System;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Plays the animations of the legs and the body from the movement and the digging and turns the miner to its side</summary>
    public class MinerAnimation : MonoBehaviour
    {
        // Parameters of the Animator Controllers, an id is faster than the name every frame
        private static readonly int IsWalkingId = Animator.StringToHash("IsWalking");
        private static readonly int IsFallingId = Animator.StringToHash("IsFalling");
        private static readonly int IsDiggingId = Animator.StringToHash("IsDigging");

        [SerializeField] private World _world;
        [SerializeField] private MinerMovement _movement;
        [SerializeField] private MinerDigging _digging;
        [SerializeField] private Animator _legs;
        [SerializeField] private Animator _body;
        [SerializeField] private SpriteRenderer _legsRenderer;
        [SerializeField] private SpriteRenderer _bodyRenderer;

        private Vector3 _lastPosition;
        private bool _wasFalling;
        // The fall goes down at least 2 blocks, a drop of 1 block is a step down the stairs
        private bool _isLongFall;

        // After Update of every script -> the miner has already moved and dug in this frame
        private void LateUpdate()
        {
            bool hasFallStarted = _movement.IsFalling && !_wasFalling;
            _wasFalling = _movement.IsFalling;
            if (hasFallStarted)
            {
                // At the start of a fall the feet are still in the row above the hole
                _isLongFall = _world.IsEmpty(_movement.Cell + 2 * Vector2Int.down);
            }
            // A step down shows the walk like a step up (game.md 10)
            bool isFalling = _movement.IsFalling && _isLongFall;
            // Against a wall the player holds a direction but the miner stays -> the legs stand
            bool isWalking = !isFalling && transform.position != _lastPosition;
            _lastPosition = transform.position;
            _legs.SetBool(IsWalkingId, isWalking);
            _legs.SetBool(IsFallingId, isFalling);
            _body.SetBool(IsWalkingId, isWalking);
            _body.SetBool(IsFallingId, isFalling);
            _body.SetBool(IsDiggingId, _digging.IsDigging);
            Face(FacingDirection(hasFallStarted));
        }

        // -1 left, 1 right, 0 keeps the side, toward the block while digging, else where the player walks (game.md 10)
        private int FacingDirection(bool hasFallStarted)
        {
            if (_digging.IsDigging)
            {
                // A block straight above or below has no side
                return Math.Sign(_digging.Target.x - _movement.Cell.x);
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
