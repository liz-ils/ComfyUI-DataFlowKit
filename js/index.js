import { app } from "../../../scripts/app.js";

app.registerExtension({
  name: "DFK.DataFlowKit",
  async beforeRegisterNodeDef(nodeType, nodeData, app) {
    if (nodeData.name === "DFK_BatchParameterLoader") {
      const onNodeCreated = nodeType.prototype.onNodeCreated;
      nodeType.prototype.onNodeCreated = function () {
        onNodeCreated?.apply(this, arguments);
        this.addWidget("button", "Load Columns", null, async () => {
          // TODO: file read -> get column names -> update widget.options.values
        });
      };
    }
  },
});
