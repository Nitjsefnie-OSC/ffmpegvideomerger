import sys

from merger import *
from tqdm import tqdm

# USER-DEFINED CONSTANTS:

# STARTDATE = ""
ENDDATE = ""
STARTDATE = "2026/9/9"
# ENDDATE = "2026/7/31"
# VIDEOSFROM = "D:\\Videos\\NVIDIATEST\\"
VIDEOSFROM = "D:\\Videos\\NVIDIA\\"
# VIDEOSTO = "D:\\Videos\\NVIDIAOUTPUT\\"
VIDEOSTO = "E:\\Videos\\NVIDIA\\"


# INTERNAL CONSTANTS:

DEFAULT_START_DATE = dt.datetime(1, 1, 1)
DEFAULT_END_DATE = dt.datetime(9999, 12, 31)
GLOBAL_COUNT = 0
FFMPEG_INPUT_FILE = "ffmpeg_input_list.txt"
METADATA_FILE = "metadata.txt"
SCRIPT_WORKING_DIRECTORY = os.getcwd()

if not STARTDATE or STARTDATE == "":
    STARTDATE = DEFAULT_START_DATE
else:
    STARTDATE = dt.datetime.strptime(STARTDATE, "%Y/%m/%d")

if not ENDDATE or ENDDATE == "":
    ENDDATE = DEFAULT_END_DATE
else:
    ENDDATE = dt.datetime.strptime(ENDDATE, "%Y/%m/%d")

def amerge():
    videolist = get_all_videos_in_subfolders(VIDEOSTO+"backup")
    tmpoutput = []
    with tqdm(videolist, file=sys.stdout, position=0, leave=True) as mytqdm:
        for i in mytqdm:
            foldername = os.path.basename(re.match("^(.*) \\d{4}\\.\\d{2}\\.\\d{2}.*$", i).group(1))
            outputfile = VIDEOSFROM+foldername+"\\"+os.path.basename(i)
            ffmpegstring = f"ffmpeg -y -i \"{i}\" -c:v copy -c:a aac -ac 2 -filter_complex amerge=inputs=2 \"{outputfile}\""
            mytqdm.set_description(outputfile)
            tqdm.write(outputfile)
            objrun = subprocess.run(ffmpegstring, stderr=subprocess.STDOUT, stdout=subprocess.PIPE, check=True)
            tmpoutput.append(objrun.stdout)
    return

def amix():
    videolist = get_all_videos_in_subfolders(VIDEOSTO+"backup")
    tmpoutput = []
    with tqdm(videolist, file=sys.stdout, position=0, leave=True) as mytqdm:
        for i in mytqdm:
            foldername = os.path.basename(re.match("^(.*) \\d{4}\\.\\d{2}\\.\\d{2}.*$", i).group(1))
            outputfile = VIDEOSFROM+foldername+"\\"+os.path.basename(i)
            ffmpegstring = f"ffmpeg -y -i \"{i}\" -c:v copy -c:a aac -b:a 196k -filter_complex \"[0:a]amix=inputs=2[aout]\" -map 0:v -map \"[aout]\" -map_metadata 0 \"{outputfile}\""
            mytqdm.set_description(outputfile)
            objrun = subprocess.run(ffmpegstring, stderr=subprocess.STDOUT, stdout=subprocess.PIPE, check=True)
            tqdm.write(outputfile)
            tmpoutput.append(objrun.stdout)
    return

def genffprobe(videossplitbydate):
    abc = Path(SCRIPT_WORKING_DIRECTORY) / "ffprobe_output.txt"
    with open(abc, "wb") as f:
        for i in videossplitbydate[0]:
            f.write(f"{i}\n".encode("utf-8"))
            ffprobe_string = ["ffprobe", i]
            fff = subprocess.run(ffprobe_string, stderr=subprocess.STDOUT, stdout=subprocess.PIPE)
            f.write(fff.stdout)
            f.write("\n".encode("utf-8"))

def strip_folder_name_from_merged_clips(videolist: list[str], working_directory: str):
    os.chdir(working_directory)
    for i in videolist:
        newname = re.search(r"^.*(\d{4}_\d{2}_\d{2}\.mp4)$", os.path.basename(i)).group(1)
        os.rename(os.path.basename(i), newname)

def main():
    multiple_audio_track_clips = []
    multiple_audio_track_clips_dates = []
    with open("tmp_clip_has_multiple_audio_tracks.txt", "r") as f:
        lines = f.read().split("\n")
        for i in lines:
            # if clip has multiple audio tracks
            if "True" in i:
                i = re.sub("^\"(.*)\" .*$", "\\1", i)
                multiple_audio_track_clips.append(i)
                multiple_audio_track_clips_dates.append(get_date(i))
    unique_multiple_audio_track_clips_dates = list(set(multiple_audio_track_clips_dates))
    unique_multiple_audio_track_clips_dates.sort()
    unique_multiple_audio_track_clips_dates_str = []
    for i in unique_multiple_audio_track_clips_dates:
        unique_multiple_audio_track_clips_dates_str.append(i.strftime("%Y.%m.%d"))
    videolist = get_all_videos_in_subfolders(VIDEOSFROM)
    unique_dates = get_unique_dates(videolist)
    videossplitbydate = []
    for i in unique_dates:
        i_datetime = dt.datetime.strptime(i, "%Y.%m.%d")
        if STARTDATE < i_datetime < ENDDATE:
            videossplitbydate.append(get_videos_by_date(videolist, i))
    tmp = []
    for i in videossplitbydate:
        tmp.extend(i)
    with tqdm(videossplitbydate, file=sys.stdout, position=0, leave=True) as mytqdm:
        for i in mytqdm:
            videoname = os.path.basename(i[0]).split(" - ")[0].replace(" ", "_").replace(".", "_").replace("'", "") + ".mp4"
            mytqdm.set_description(videoname)
            outputfilepath = VIDEOSTO+videoname
            merge_clips(i, outputfilepath, merge_2_audio_tracks=False, audio_encoding="aac", video_encoding="av1_nvenc")
            tqdm.write(videoname)

if __name__ == "__main__":
    main()