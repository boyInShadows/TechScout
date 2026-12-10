"""Short, local term explanations; no model, network request, or user data needed."""

import html
import re


TERMS = {
    "LLM": (r"LLMs?", "Large language model: an AI model trained to understand and generate text."),
    "RAG": (r"RAGs?", "Retrieval-augmented generation: giving an AI relevant documents to help it answer."),
    "CLI": (r"CLIs?", "Command-line interface: use a tool by typing commands."),
    "API": (r"APIs?", "A defined interface that lets programs request data or actions from other software."),
    "SDK": (r"SDKs?", "Libraries and tools for building software for a service or platform."),
    "Inference": (r"inference", "Running a trained AI model to generate an answer or prediction."),
    "Tokenization": (r"tokeniz(?:ation|es|ers?)", "Splitting text into chunks called tokens that an AI model processes."),
    "Checkpoint": (r"checkpoints?", "Saved model or program state that can be loaded again."),
    "Red-teaming": (r"red[ -]teaming", "Adversarial testing that tries to trick or misuse a system to find weaknesses."),
    "CPU": (r"CPUs?", "The computer's main processor for general program instructions."),
    "GPU": (r"GPUs?", "A processor optimized for parallel calculations, used for graphics and AI."),
    "CUDA": (r"CUDA", "NVIDIA's platform for running parallel computations on its graphics processors."),
    "Metal": (r"(?-i:Metal)", "Apple's interface for programming graphics and calculations on its GPUs."),
    "Vulkan": (r"Vulkan", "A cross-platform interface for programming GPU graphics and calculations."),
    "Zig": (r"(?-i:Zig)", "A programming language used for software needing close control of hardware and memory."),
    "Kernel": (r"kernels?", "An operating-system core; in GPU computing, a function run in parallel on the graphics card."),
    "SVG": (r"SVGs?", "A vector-image format: diagrams stay sharp when resized and can be edited."),
    "PNG": (r"PNGs?", "A pixel-image format with lossless compression and support for transparent backgrounds."),
    "BPMN": (r"BPMN", "Business Process Model and Notation: a standard for drawing business workflows."),
    "Terraform": (r"Terraform", "A tool for defining and managing infrastructure using configuration files."),
    "HTML": (r"HTML", "Markup defining a web page's content and structure."),
    "CSS": (r"CSS", "Style rules controlling a web page's layout, colors, and fonts."),
    "JSON": (r"JSON", "A text format for structured data, using objects and lists."),
    "PHP": (r"PHP", "A programming language commonly used for server-side web applications."),
    "Laravel": (r"Laravel", "A PHP framework for building web applications."),
    "Vue": (r"Vue(?:\.js)?", "A JavaScript framework for building interactive web interfaces."),
    "Inertia": (r"Inertia(?:\.js)?", "Connects server-side routing to JavaScript pages without a separate API."),
    "Tailwind CSS": (r"Tailwind(?: CSS)?", "A CSS framework that styles interfaces using small utility classes."),
    "shadcn-vue": (r"shadcn-vue", "A collection of customizable Vue interface components."),
    "UI": (r"UI", "User interface: the screens and controls a person interacts with."),
    "gVisor": (r"gVisor", "A sandbox that isolates container programs through a separate application kernel."),
    "OCI": (r"OCI", "Open Container Initiative: standards for packaging, sharing, and running containers."),
    "EROFS": (r"EROFS", "A Linux read-only filesystem used for compressed, unchanging system or container images."),
    "APFS": (r"APFS", "Apple's filesystem, which organizes files on disk."),
    "NTFS": (r"NTFS", "A Windows filesystem used to organize files on disk."),
    "VM": (r"VMs?", "Virtual machine: a simulated computer running its own operating system."),
    "WSL2": (r"WSL\s?2", "Windows Subsystem for Linux 2: runs Linux on Windows using a lightweight virtual machine."),
    "Docker": (r"Docker", "Tools for building and running applications in containers."),
    "Kubernetes": (r"Kubernetes|k3s", "A system for deploying, scaling, and managing containerized applications."),
    "Container": (r"(?:Linux|Docker|OCI) containers?", "An isolated application environment packaged with its required software."),
    "Go": (r"in (?:pure )?(?-i:Go)|(?-i:Go) (?:kernel|code|language|program)|Golang",
           "A compiled programming language often used for server and systems software."),
    "System call": (r"syscalls?|system calls?", "A program's request to the operating system for services such as files or networking."),
    "Daemon": (r"daemons?", "A program that runs in the background to provide a service."),
    "Unprivileged": (r"unprivileged", "Runs without administrator/root permissions."),
    "SQLite": (r"SQLite", "A database engine that stores a database in a local file without a separate server."),
}


def term_notes(text, budget=1800):
    matches = []
    for name, (pattern, meaning) in TERMS.items():
        match = re.search(r"(?<!\w)(?:" + pattern + r")(?!\w)", text, re.I)
        if match:
            matches.append((match.start(), name, meaning))
    lines, used = [], 0
    for _, name, meaning in sorted(matches):
        line = f"{name}: {meaning}"
        cost = len(line.encode("utf-16-le")) // 2 + bool(lines)
        if used + cost > budget:
            break
        lines.append(html.escape(line))
        used += cost
    return "\n".join(lines)
