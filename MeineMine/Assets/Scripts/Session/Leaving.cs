using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace MeineMine
{
    /// <summary>Loads a scene or quits the game a moment after a click -> the click is heard and the button drawn released</summary>
    public static class Leaving
    {
        // Loading freezes the picture and destroys ClickSound with the old scene -> the button is drawn released and the click starts first
        private const int FramesBeforeLoad = 2;
        // Seconds, quitting stops the sound output -> the click needs time to come out of the speakers
        private const float QuitDelay = 0.15f;

        /// <summary>A coroutine of the screen with the button, the screen has to stay active until the load</summary>
        public static IEnumerator LoadScene(string sceneName)
        {
            for (int frame = 0; frame < FramesBeforeLoad; frame++)
            {
                yield return null;
            }
            SceneManager.LoadScene(sceneName);
        }

        /// <summary>Quits the build only, in the editor it does nothing</summary>
        public static IEnumerator Quit()
        {
            yield return new WaitForSecondsRealtime(QuitDelay);
            Application.Quit();
        }
    }
}
