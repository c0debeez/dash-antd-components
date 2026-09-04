import React from "react";
import AntdTimeline from "antd/es/timeline";
import { TimelineItemProps } from "props/shared/compound";
import { Compound } from "../../Compound";

/** Timeline.Item */
const TimelineItem = (props: TimelineItemProps) => (
    <Compound component={AntdTimeline.Item} dashProps={props} eventMode="none" />
);

export default TimelineItem;
