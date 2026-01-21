const express = require('express')
const app = express();
const http = require('http')
const server = http.createServer(app)
const { Server } = require('socket.io');
const io = new Server(server, {
  cors: {
    origin: "*",
    methods: ["GET", "POST"]
  }
});


const logs = [];
const MAX_LOGS = 300;

function addLog(entry) {
  logs.push(entry);
  if (logs.length > MAX_LOGS) logs.shift();
}

const cors = require("cors");
app.use(cors());

app.use(express.json())
app.use(express.static("public"));

app.get("/logs", (req, res) => {
  res.json(logs);
});

app.post("/webhook/log", (req, res) => {
  const entry = {
    time_stamp: new Date().toISOString(),
    ...req.body,
  };

  addLog(entry);
  io.emit("log", entry);

  res.sendStatus(204);
});



io.on("connection", (socket) => {
  socket.emit("init", logs)
})

server.listen(3000, () => {
  console.log('listening on *:3000')
})