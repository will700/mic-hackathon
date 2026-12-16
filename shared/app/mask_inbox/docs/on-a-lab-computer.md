# On a lab computer

Here the tool runs all the time on one computer, for example next to the microscope or in a server room, and you open its page from your own desk. It is still made for one person at a time. If you use it on the computer you sit at, the [Quick start](quick-start.md) is enough.

**If the container dies, nothing is lost.** Your images, the results, every decision and the settings of the page are in a folder of the computer itself, and not in the container. You can stop the container, delete it and build it again, and it goes on where it was. The one thing you can lose is that folder, so [back it up](on-a-lab-computer.md#backup).

You need a Linux computer with [Docker](https://docs.docker.com/engine/install/).

## Start it

Get the code, and go to the folder for this:

```sh
git clone https://github.com/will700/mic-hackathon.git
cd mic-hackathon/shared/app/server
```

Copy the file with the settings, and make the folder that will hold your images and results:

```sh
cp example.env .env
mkdir data
```

Open `.env` and say what is in your images. If `id -u` does not print 1000, set `MASKCHECK_USER` too. Then start it:

```sh
docker compose up -d
```

The first time takes a few minutes. After that the tool runs, also when the computer starts again. On that computer, the page is at `http://localhost:8321`.

**If something is wrong,** `docker compose logs` says what. `docker compose ps` shows `healthy` when the tool is well.

## Open the page from your desk

The page has no password, so only the lab computer itself can open it. From your desk, go through SSH. In the next line, write the name of the lab computer, and your name on it:

```sh
ssh -N -L 8321:localhost:8321 you@lab-computer
```

Leave it running, and open `http://localhost:8321` in your browser. To stop, press Ctrl-C.

> Do not publish the port of the page to the network. Everyone who can reach it could see your images and decide about them.

## Give it images

Save them in `data/images` and `data/masks`, as in [Your folder](your-folder.md#the-files). The tool finds them by itself.

Or let your software [send them](sending-images.md). On the lab computer it uses `http://localhost:8321/cases`. For other computers, set `MASKCHECK_PASSWORD` in `.env`, and type `docker compose up -d` again. In the container, this takes the place of the button "Let other computers send images". The address is then `http://lab-computer:8400/cases`, [with the password](sending-images.md#from-another-computer).

To be told each decision, set `MASKCHECK_NOTIFY` to [your own address](receiving-decisions.md), or set it on the page "Connect your lab". The address and the signing secret are kept in `data/.config`. If your program runs on the lab computer, outside the container, the address starts with `http://host.docker.internal`, and the program must listen on `0.0.0.0`.

**One or two masks for each image?** Then the judge needs a [model file](your-folder.md#one-or-two-masks). The tool fetches it once, into `data/.cache`.

## Backup

Everything is in the folder `data`. Stop the tool, copy the folder and your settings, and start the tool again:

```sh
docker compose stop
tar czf backup.tgz data .env
docker compose start
```

To go back to a backup, or to move to another computer:

```sh
docker compose down
mv data data-before
tar xzf backup.tgz
docker compose up -d
```

Keep `data` on a disk of the computer, and not on a network drive. The tool must know that a file is really saved, and that no second one works in the same folder. Not every network drive can promise that.

## A new version

Make a backup first. Then:

```sh
git pull
docker compose up -d --build
```

If the judge has changed, every image is judged again. What you decided stays.

## Without Docker

Put [uv](https://docs.astral.sh/uv/getting-started/installation/) in `/usr/local/bin`, and the code in `/opt/mic-hackathon`. Copy the settings, and say in `/etc/maskcheck.env` what is in your images:

```sh
sudo cp /opt/mic-hackathon/shared/app/server/example.env /etc/maskcheck.env
sudo chmod 600 /etc/maskcheck.env
```

Then the tool runs as a service of Linux, with its images and results in `/srv/maskcheck/data`:

```sh
sudo useradd --system --create-home --home-dir /srv/maskcheck maskcheck
sudo cp /opt/mic-hackathon/shared/app/server/maskcheck.service /etc/systemd/system/
sudo systemctl enable --now maskcheck
```

`journalctl -u maskcheck` shows what it says. When the tool is well, `curl http://localhost:8321/healthz` answers `{"ok":true}`. `MASKCHECK_DATA`, `MASKCHECK_USER` and `MASKCHECK_MEMORY` are only for Docker.

## Settings

Every option can come from the environment, with Docker or without: `--no-browser` is `MASKCHECK_NO_BROWSER=1`. An option that you type wins. `maskcheck serve --help` lists them.
