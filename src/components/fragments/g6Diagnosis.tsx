import BugOutlined from "@ant-design/icons/es/icons/BugOutlined";
import type { NodeData } from "@antv/g6";
import { Flex, Typography } from "antd";
import React from "react";

const COLORS = {
    "pre-inspection": "#3fc1c9",
    problem: "#8983f3",
    inspection: "#f48db4",
    solution: "#ffaa64",
};

export default function DiagnosisNode({ data }: { data: NodeData }) {
    const { text, type } = data.data || {};
    const color = data.states?.includes("active") ? "#f6c523" : COLORS[String(type)];
    return (
        <Flex
            style={{
                width: "100%",
                height: "100%",
                background: color,
                border: `3px solid ${data.states?.includes("selected") ? "#000" : color}`,
                borderRadius: 16,
                cursor: "pointer",
            }}
            align="center"
            justify="center"
        >
            <Flex vertical style={{ padding: "8px 16px", textAlign: "center" }} align="center" justify="center">
                {type === "problem" && <BugOutlined style={{ color: "#fff", fontSize: 24, marginBottom: 8 }} />}
                <Typography.Text style={{ color: "#fff", fontWeight: 600, fontSize: 16, fontFamily: "inherit" }}>
                    {String(text ?? "")}
                </Typography.Text>
            </Flex>
        </Flex>
    );
}
