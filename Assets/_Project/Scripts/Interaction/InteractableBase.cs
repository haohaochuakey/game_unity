using System.Collections.Generic;
using UnityEngine;

namespace TheLastRoom.Interaction
{
    public abstract class InteractableBase : MonoBehaviour, IInteractable
    {
        [SerializeField] private string prompt = "Dùng";

        private static readonly List<InteractableBase> registry = new List<InteractableBase>();

        private Collider[] focusColliders;

        /// <summary>Every enabled interactable in the scene. Kept by OnEnable/OnDisable.</summary>
        public static IReadOnlyList<InteractableBase> All => registry;

        public virtual string Prompt => prompt;

        public virtual bool IsAvailable => isActiveAndEnabled;

        /// <summary>
        /// Live world bounds of everything the interactable owns. Aim assist uses it so
        /// decorative children (keys, hinges, paper edges) never steal the focus.
        /// </summary>
        public Bounds FocusBounds
        {
            get
            {
                if (focusColliders == null || focusColliders.Length == 0)
                {
                    focusColliders = GetComponentsInChildren<Collider>(true);
                }

                if (focusColliders.Length == 0)
                {
                    return new Bounds(transform.position, Vector3.one * 0.25f);
                }

                Bounds bounds = focusColliders[0].bounds;
                for (int i = 1; i < focusColliders.Length; i++)
                {
                    Collider collider = focusColliders[i];
                    if (collider != null)
                    {
                        bounds.Encapsulate(collider.bounds);
                    }
                }

                return bounds;
            }
        }

        public Vector3 FocusPoint => FocusBounds.center;

        public void Interact()
        {
            if (IsAvailable)
            {
                OnInteract();
            }
        }

        protected abstract void OnInteract();

        protected void SetPrompt(string value)
        {
            prompt = value;
        }

        protected virtual void OnEnable()
        {
            if (!registry.Contains(this))
            {
                registry.Add(this);
            }
        }

        protected virtual void OnDisable()
        {
            registry.Remove(this);
        }
    }
}
