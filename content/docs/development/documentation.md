+++
weight = 90200
title = 'Writing Documentation'
+++
This page describes how to write documentation for the Bus Pirate firmware. The Bus Pirate firmware is open source and the documentation is open source too.

- This site is built using [Hugo](https://gohugo.io/documentation/), a static site generator, with the [Lotus Docs theme](https://lotusdocs.dev/).
- [autosnip](https://github.com/DangerousPrototypes/BusPirate-docs-hugo/blob/main/tools/autosnip.py) is a Python script that automatically generates the terminal output for the documentation.
- [autocast](https://github.com/DangerousPrototypes/BusPirate-docs-hugo/blob/main/tools/autocast.py) is a Python script that captures terminal screencasts to use with the [asciinema player](https://docs.asciinema.org/manual/player/).

Why scripts? The goal is to automate documentation updates when the firmware changes. 

## Install

### Requirements

- **git**
- **Go ≥ v1.21**
- **Hugo ≥ v0.140.0** (**Extended Version**)

### Install Hugo

Install the [Hugo CLI](https://github.com/gohugoio/hugo/releases/latest), using the specific instructions for your operating system below:

{{< tabs tabTotal="4">}}
{{% tab tabName="Linux" %}}

Your Linux distro’s package manager may include Hugo. If this is the case, install it directly using your distro’s package manager – for instance, in Ubuntu, run the following command. This will install the extended edition of Hugo:

```shell
sudo apt install hugo
```

{{% /tab %}}
{{% tab tabName="Homebrew (macOS)" %}}

If you use the package manager [Homebrew](https://brew.sh/), run the `brew install` command in your terminal to install Hugo:

```shell
brew install hugo
```

{{% /tab %}}
{{% tab tabName="Windows (Chocolatey)" %}}

If you use the package manager [Chocolatey](https://chocolatey.org/), run the `choco install` command in your terminal to install Hugo:

```shell
choco install hugo --confirm
```

{{% /tab %}}
{{% tab tabName="Windows (Scoop)" %}}

If you use the package manager [Scoop](https://scoop.sh/), run the `scoop install` command in your terminal to install Hugo:

```shell
scoop install hugo
```

{{% /tab %}}
{{< /tabs >}}

### Install Bus Pirate Docs

```shell
hugo mod init github.com/DangerousPrototypes/BusPirate-docs-hugo.git
```

Hugo can grab the docs from the git repository and setup all the needed modules.

### Start the server

```shell
hugo serve -D
```
This starts a local server on port 1313 that will update as you make changes to the docs. Open your web browser and go to [http://localhost:1313](http://localhost:1313).

## Static Terminal Output

{{< term "Bus Pirate [/dev/ttyS0]" >}}
<span style="color:#96cb59">SPI></span> m
<span style="color:#bfa530">
<span style="color:#bfa530">Mode selection</span></span>

{{< /term >}}

To avoid using screenshots, which have variable quality and aren't screen reader friendly, most of the Bus Pirate terminal output is shown as actual text inside terminal tag. 

### Write an autosnip script

```
m hiz
# change-mode
m
x
# stop
W 5 100
```

`autosnip.py` sends commands to the Bus Pirate and logs terminal output in VT100 format and HTML. Each ordinary line is a command: the tool sends it, presses Enter, and waits for the prompt before continuing.

```
# change-mode
```

Each script can create multiple terminal capture files. The # character followed by a file name begins capturing. The script above will create a file called ```change-mode.vt1``` and ```change-mode.html```. By default files are saved in the ```/static/snippets/``` directory.

**Note: do not include the file extension in the name. The script will add the correct extension.**

```
# stop
```
This line ends the capture. 

Only output between the ```# change-mode``` and ```# stop``` lines will be captured. The lines before and after are not captured, and can be used to configure and prepare the "scene".

### Automatic toolbar configuration

Before processing the command file, `autosnip.py` enters the `c` configuration menu, disables the ANSI toolbar, exits, and saves `bpconfig.bp`. This prevents toolbar redraws from polluting static captures.

Use `--toolbar on` to override the default when toolbar output is intentionally required. Toolbar setup happens before the first capture starts and is not included in its output.

Close any other serial terminal before running the script. If a command file formats or replaces internal storage, enter and exit `c` again after the destructive operation to recreate `bpconfig.bp`.

### Capture Terminal Output

```
python autosnip.py -p COM34 -i commands.txt -d
```

- ```-p``` specifies the Bus Pirate serial port.
- ```-i``` specifies the input file with the commands to send to the Bus Pirate.
- ```-d``` enables debug output. This is useful to see what the script is doing, and to help troubleshoot any problems.
- `--toolbar off|on` saves the selected toolbar state before capture. The autosnip default is `off`.


### Add to the Documentation

```go
{{</* termfile source="static/snippets/change-mode.html" /*/>}}
```

Use the ```termfile``` short code to display the file in the documentation. The autosnip.py script will save html files in the ```/static/snippets/``` directory by default. 

## asciinema Screencasts

{{< asciicast src="/screencast/tut-power-supply.json" poster="npt:0:14"  idleTimeLimit=2 >}}

ascinema is a terminal screencast tool that can be used to record and share terminal sessions. It replays VT100 output in a web browser, so it is much lighter weight than a video file.

### Write an autocast script

```
rm bpled.bp
m led
3
# tut-power-supply
W # W - enable PSU (interactive)
5
100
W 5 100 # W 5 100 - enable PSU (command line options)
W 5 # W 5 - enable PSU (default current limit)
w # w - disable PSU
# stop
m hiz
```

`autocast.py` captures terminal screencasts for the asciinema player. Ordinary command lines are typed character-by-character, followed by Enter; the tool waits for the prompt before continuing.

```
# tut-power-supply
```

As above, the # character followed by a file name begins capturing and ```# stop``` ends. The script above will save output to files in the ```/static/screencast/``` directory.

**NOTE: DO NOT include the file extension in the name.**

```
W # W - enable PSU (interactive)
```

Text after # following a command is saved as a marker in the screencast. Please include markers for major steps in the tutorial.

### Control keys, delays, and fullscreen applications

The autosnip and autocast tools share the same additional directives. A raw key directive is sent atomically without appending Enter:

```text
<ctrl-q wait=prompt>
<ctrl-s wait=0.5>
<tab>
<esc>
<f10>
<left wait=0.5>
```

Supported keys include:

- `ctrl-a` through `ctrl-z`
- `tab`, `esc`, `enter`, `backspace`
- Up, Down, Left, and Right arrows
- Home, End, Page Up, Page Down, Insert, and Delete
- F1 through F12

Combine several keys with `keys`:

```text
<keys ctrl-s,enter wait=0.5>
```

Use `wait=prompt` when the key exits an application and returns to the command prompt. Use a numeric delay, such as `wait=0.5`, when the terminal remains inside a fullscreen application. Raw key names are sent without extra newline bytes, and terminal escape sequences are kept intact.

Launch a fullscreen command with `<command>` when waiting for the command prompt would block progress:

```text
<command edit notes.txt wait=1>
<delay 1>
<ctrl-s wait=0.5>
<ctrl-q wait=prompt>
```

`<command ...>` appends Enter but waits for the specified interval instead of a prompt. `<delay seconds>` pauses before the next script line.

The first `# <capture-name>` starts a capture. `# stop` closes it. A later `# <capture-name>` starts another capture, allowing hidden setup or cleanup between recordings. A command-line comment remains a cast chapter marker:

```text
edit notes.txt # Open the text editor
```

### Capture Terminal Output

```shell
python autocast.py -p COM34 -i commands.txt -d
```

- ```-p``` specifies the Bus Pirate serial port.
- ```-i``` specifies the input file with the commands to send to the Bus Pirate.
- ```-d``` enables debug output. This is useful to see what the script is doing, and to help troubleshoot any problems.
- `--toolbar off|on` saves the selected toolbar state before capture. The autocast default is `on`.


{{% alert context="info" %}}
`autocast.py` enables the ANSI toolbar through `c`, exits the menu, and saves `bpconfig.bp` before the first capture. The setup is not recorded, but later toolbar redraws remain in the asciinema output.
{{% /alert %}}

### Add to the Documentation

```go
{{</* asciicast src="/screencast/tut-power-supply.json" poster="npt:0:14" /*/>}}
```

Use the ```asciicast``` short code to display the screencast in the documentation. autodoc.py will save json files in the ```/static/screencast/``` directory by default. 

### Refresh the command reference captures

The command-reference snippets and casts that do not require a specific attached device are maintained in the master files `tools/cmdref-snip.txt` and `tools/cmdref-cast.txt`. Refresh both phases with one command from `docs-hugo/tools/`:

```shell
python capture_cmdref.py -p COM34
```

To work on one phase at a time, use `--snips-only` or `--casts-only`.

The wrapper:

1. Audits command-reference capture links and stops if a `cmdref-*` reference is neither included nor classified as an exception.
2. Formats internal storage at the start of the snippet run, then enters and exits `c` to recreate `bpconfig.bp` in a known clean state.
3. Runs the static snippets with the toolbar disabled.
4. Runs the casts with the toolbar enabled.
5. Reports captures that require a particular connected device, adapter, or board target and are intentionally maintained outside the master refresh.

Use `--dry-run` to print the commands and coverage report without opening a serial port. The master run includes PSU, PWM, pin, bus-syntax, and formatting demonstrations. Captures that require a specific external chip, memory device, sensor, or USB-PD adapter remain in separate scripts so the required hardware can be attached manually.

## Resources

### Files


{{% readfile "/_common/_footer/_footer-files.md" %}}

### Community


{{% readfile "/_common/_footer/_footer-community.md" %}}
