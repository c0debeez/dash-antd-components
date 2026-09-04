import React from "react";
import SocketIOImpl from "../../SocketIO";
import { SocketIOProps } from "props/extensions/SocketIO";

/** Async forwarding entry for SocketIO. */
const SocketIO = (props: SocketIOProps) => <SocketIOImpl {...props} />;

export default SocketIO;
