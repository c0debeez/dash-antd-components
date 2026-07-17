import React from "react";
import { MessageProps } from "props/antd";

import MessageComponent from "../../fragments/Message";

/** Message */
const Message = (props: MessageProps) => <MessageComponent {...props} />;

export default Message;
