using System;
using UnityEngine;
using TheLastRoom.Player;

namespace TheLastRoom.World
{
    [RequireComponent(typeof(BoxCollider))]
    public sealed class ExitTrigger : MonoBehaviour
    {
        public event Action Entered;

        private bool fired;

        private void OnTriggerEnter(Collider other)
        {
            if (fired || other.GetComponentInParent<PlayerController>() == null)
            {
                return;
            }

            fired = true;
            Entered?.Invoke();
        }
    }
}
