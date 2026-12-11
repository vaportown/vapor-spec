# Host capability conformance cases

These synthetic records describe one host offering an operation on one explicitly connected profile. Each trace runs with a fresh in-memory replica. A saved checkpoint represents its durable replica state. The receiver treats the authenticated host, audience and allowed namespace as transport inputs. The body cannot set those inputs. An unknown schema at a newer revision hides an obsolete offer until a supported revision arrives.

The signals use a logical clock shared by this fixture. A production receiver must bound clock uncertainty and keep its expiry deadline across reconnect. Once disconnected, a peer can show when it last observed an offer. Only the host evaluating a request with a current grant and fresh local evidence can admit it. Tests include revocation, delivery order, restart, expiry, wrong issuer, blocked disclosure, kind version and an extension outside its own namespace. Run them with the standard repository test command.
