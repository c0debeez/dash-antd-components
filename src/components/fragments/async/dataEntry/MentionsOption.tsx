import React from "react";
import AntdMentions from "antd/es/mentions";
import { MentionsOptionProps } from "props/compound";
import { Compound } from "../../Compound";
/** Mentions.Option */
const MentionsOption = (props: MentionsOptionProps) => (
    <Compound component={AntdMentions.Option} dashProps={props} eventMode="none" />
);
export default MentionsOption;
