# 2400. Model personal work and compare Fuel across like tasks

## Status

proposed

## Context

The same person may run a parallel review, wait for a decision, or continue a task after a subscription limit. A reusable description of each job should outlive any one pane or subscription. A reader also wants to know whether today's review used an unusual amount of Fuel and how much the next one might take.

## Decision

Use the existing mission definition for executable behavior. Use *work system* for a reusable way of doing a job and *mission* for the work the person owns. Examples can combine several patterns. Give each example one primary purpose in the library. Give each step a stable identifier shared by the definition, diagram, text alternative, and expected result. A reference to an engine fixture establishes what that engine can replay. An installed host running the example establishes what a person can use.

Compare like units on the same price basis. Make the reference population visible. A turn can use other turns in the session as specified in `session.stats.turn-relative`. A chapter can use completed chapters across the person's available trails. Deduplicate logical observations after sync or handoff. Show ranks only for sufficiently populated groups. For equal observations use their middle rank. Label partial usage while work is running. Account for limits in absolute Fuel, including any reservations the limit enforces.

For a planned task, start with historical examples comparable by task kind and routing choice. Keep the task class available at dispatch separate from labels learned at completion. Use an earlier-only baseline and track median absolute error and interval coverage with their denominators. Report per-class quality and the share of tasks with a known outcome. A passing check, user acceptance, and a judge's opinion answer different questions. If a judge is enabled, budget it, sample across task kinds including ordinary successes, and compare judgments against independent known outcomes before relying on them. Improving the next forecast may only require a better comparison group.

## Alternatives

A new modeling language would require a second execution contract. The existing definitions and pinned program engine already express steps and effects. Normalizing a gauge against the largest observation would let a single expensive run obscure differences among everyday tasks.

## Consequences

An unpriced turn, a new installation, a cancelled task and a completed task with zero usage each have a distinct presentation. Figures for a moving task can change as usage arrives. A forecast can have too little evidence to display, even when a completed task has a precise Fuel total.
