using UnityEngine;

namespace MeineMine
{
    /// <summary>Plays a collapse from where the ceiling fell, its range is the one of the rumble in ScreenShake</summary>
    public class CollapseSound : DistantSound
    {
        [SerializeField] private Ceiling _ceiling;
        [SerializeField] private AudioClip _clip;

        private void OnEnable()
        {
            _ceiling.CeilingCollapsed += OnCeilingCollapsed;
        }

        private void OnDisable()
        {
            _ceiling.CeilingCollapsed -= OnCeilingCollapsed;
        }

        private void OnCeilingCollapsed(CrackingGroup group)
        {
            PlayFrom(_clip, group.NearestTo(MinerCell));
        }
    }
}
