using UnityEngine;

namespace MeineMine
{
    /// <summary>Warns of a cracking ceiling from where it cracks, once at each stage of the cracks</summary>
    public class CrackSound : DistantSound
    {
        [SerializeField] private Ceiling _ceiling;
        [Tooltip("The ceiling started to crack")]
        [SerializeField] private AudioClip _firstStageClip;
        [Tooltip("The warning ended, the ceiling can fall any second")]
        [SerializeField] private AudioClip _secondStageClip;

        private void OnEnable()
        {
            _ceiling.CrackStarted += OnCrackStarted;
        }

        private void OnDisable()
        {
            _ceiling.CrackStarted -= OnCrackStarted;
        }

        private void OnCrackStarted(CrackingGroup group)
        {
            PlayFrom(group.CanFall ? _secondStageClip : _firstStageClip, group.NearestTo(MinerCell));
        }
    }
}
