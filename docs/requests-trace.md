# A static trace through Requests

Follow requests.get from the public interface to the call to send. The [README](https://github.com/psf/requests/blob/c184a0aa7339f34552864ca8adcd1b9b5191e9ea/README.md), [license](https://github.com/psf/requests/blob/c184a0aa7339f34552864ca8adcd1b9b5191e9ea/LICENSE) and modules below share the same pinned revision.

| Observation | Source | Storyboard |
|---|---|---|
| get forwards the GET method | [api.py 74–87](https://github.com/psf/requests/blob/c184a0aa7339f34552864ca8adcd1b9b5191e9ea/src/requests/api.py#L74-L87) | 0–6s, URL enters get |
| request calls session.request | [api.py 24–71](https://github.com/psf/requests/blob/c184a0aa7339f34552864ca8adcd1b9b5191e9ea/src/requests/api.py#L24-L71) | 6–12s, follow the URL into the session |
| Session.request prepares the request before sending | [sessions.py 557–651](https://github.com/psf/requests/blob/c184a0aa7339f34552864ca8adcd1b9b5191e9ea/src/requests/sessions.py#L557-L651) | 12–24s, transform the request and follow it to send |

This path assumes earlier calls succeed. No target code ran. Networking, redirects and timing remain unverified.
