import React from "react";
import type { MotionGroupProps } from "props/extensions/MotionGroup";
import { renderDashSlot } from "utils/antd";
import { boundary, expanded } from "./presets";
import { useMotion } from "./useMotion";

type Props = ReturnType<typeof useMotion> &
    Required<
        Pick<MotionGroupProps, "enter" | "exit" | "delay" | "appear" | "layout" | "stagger" | "staggerDirection">
    > & { keys: string[]; signal: string; replay: number };
type Snapshot = Map<string, { rect: DOMRect; copy?: HTMLElement }>;

// Capture geometry before React moves nodes. Removed Dash children must not stay mounted during exit.
class List extends React.Component<Props> {
    root = React.createRef<HTMLDivElement>();
    animations: Animation[] = [];
    copies: HTMLElement[] = [];
    revision = 0;

    getSnapshotBeforeUpdate(prev: Props) {
        if (prev.signal === this.props.signal) return null;
        const next = new Set(this.props.keys);
        const snapshot: Snapshot = new Map();
        prev.keys.forEach((key, index) => {
            const item = this.root.current?.children[index] as HTMLElement;
            if (!item) return;
            const removed = !next.has(key);
            snapshot.set(key, {
                rect: item.getBoundingClientRect(),
                copy: removed ? (item.cloneNode(true) as HTMLElement) : undefined,
            });
        });
        return snapshot;
    }
    componentDidUpdate(_prev: Props, _state: unknown, snapshot: Snapshot | null) {
        if (snapshot) this.play(snapshot, _prev.replay !== this.props.replay);
    }
    componentDidMount() {
        if (this.props.appear || this.props.configurationError) this.play(new Map());
    }
    componentWillUnmount() {
        this.clear();
    }
    clear() {
        this.revision++;
        this.animations.forEach((animation) => animation.cancel());
        this.animations = [];
        this.copies.forEach((copy) => copy.remove());
        this.copies = [];
    }
    play(before: Snapshot, replay = false) {
        this.clear();
        const revision = this.revision;
        const {
            keys,
            enter,
            exit,
            layout,
            duration,
            exitDuration,
            easing,
            exitEasing,
            layoutEasing,
            delay,
            stagger,
            staggerDirection,
            publish,
            complete,
            configurationError,
        } = this.props;
        if (configurationError) {
            publish("error", configurationError);
            return;
        }
        const jobs: Array<{ node: HTMLElement; frames: Keyframe[]; duration: number; easing: string }> = [];
        const retained = new Set(keys);
        try {
            keys.forEach((key, index) => {
                const node = this.root.current!.children[index] as HTMLElement;
                const old = before.get(key);
                if ((!old || replay) && enter !== "none")
                    jobs.push({ node, frames: [boundary(enter), expanded(enter, node)], duration, easing });
                else if (old && layout) {
                    const rect = node.getBoundingClientRect();
                    const x = old.rect.left - rect.left,
                        y = old.rect.top - rect.top;
                    if (x || y)
                        jobs.push({
                            node,
                            frames: [{ transform: `translate(${x}px,${y}px)` }, { transform: "none" }],
                            duration,
                            easing: layoutEasing,
                        });
                }
            });
            before.forEach(({ copy, rect }, key) => {
                if (!copy || retained.has(key) || !exitDuration || exit === "none") return;
                copy.inert = true;
                copy.setAttribute("aria-hidden", "true");
                copy.querySelectorAll("[id]").forEach((item) => item.removeAttribute("id"));
                Object.assign(copy.style, {
                    position: "fixed",
                    pointerEvents: "none",
                    left: rect.left + "px",
                    top: rect.top + "px",
                    width: rect.width + "px",
                    height: rect.height + "px",
                });
                document.body.append(copy);
                this.copies.push(copy);
                jobs.push({
                    node: copy,
                    frames: [expanded(exit, copy), boundary(exit)],
                    duration: exitDuration,
                    easing: exitEasing,
                });
            });
            jobs.forEach((job, i) => {
                if (!job.duration || !job.node.animate) return;
                const order =
                    staggerDirection === "reverse"
                        ? jobs.length - i - 1
                        : staggerDirection === "center"
                          ? Math.floor(Math.abs(i - (jobs.length - 1) / 2))
                          : i;
                this.animations.push(
                    job.node.animate(job.frames, {
                        duration: job.duration,
                        easing: job.easing,
                        delay: Math.max(0, delay) + order * Math.max(0, stagger),
                        fill: "both",
                    })
                );
            });
            if (this.animations.length) publish("running");
            void Promise.all(this.animations.map((a) => a.finished)).then(
                () => {
                    if (revision !== this.revision) return;
                    this.clear();
                    complete();
                },
                () => {
                    if (revision === this.revision) {
                        this.clear();
                        publish("idle");
                    }
                }
            );
        } catch (error) {
            this.clear();
            publish("error", String(error));
        }
    }
    render() {
        const { attributes, children, keys } = this.props;
        return (
            <div {...attributes} ref={this.root}>
                {(Array.isArray(children) ? children : children == null ? [] : [children]).map((child, index) => (
                    <div key={keys[index]} style={{ minWidth: 0 }}>
                        {renderDashSlot(child)}
                    </div>
                ))}
            </div>
        );
    }
}

export default function MotionGroup(props: MotionGroupProps) {
    const {
        itemKeys,
        replay = 0,
        animation = "fadeUp",
        enter = animation,
        exit = animation,
        delay = 0,
        stagger = 60,
        staggerDirection = "forward",
        layout = false,
        appear = true,
        ...common
    } = props;
    const motion = useMotion(common);
    const count = React.Children.count(motion.children);
    const keys = itemKeys?.map(String) ?? Array.from({ length: count }, (_, i) => String(i));
    const invalid = keys.length !== count || new Set(keys).size !== count;
    const error = invalid ? "itemKeys must match children and contain unique keys" : motion.configurationError;
    const signal = JSON.stringify([
        keys,
        replay,
        enter,
        exit,
        layout,
        delay,
        stagger,
        staggerDirection,
        motion.duration,
        motion.easing,
        error,
    ]);
    return (
        <List
            {...motion}
            replay={replay}
            configurationError={error}
            keys={invalid ? Array.from({ length: count }, (_, i) => String(i)) : keys}
            {...{ enter, exit, delay, stagger, staggerDirection, layout, appear, signal }}
        />
    );
}
