import React from "react";
import { EventSourceProps } from "props/extensions/EventSource";
import EventSourceRuntime from "../fragments/EventSource";

/** EventSource */
const EventSource = (props: EventSourceProps) => <EventSourceRuntime {...props} />;

export default EventSource;
