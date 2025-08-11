import lzma
from hashlib import blake2b
import numpy as np
import math
import os

'''
 choose settings for the compressor. Changing this may change results. 
 '''
my_filters = [
    {"id": lzma.FILTER_LZMA2, "mode": lzma.MODE_NORMAL, "preset": 9}
]
#the file used for compression testing.
compressed_file_name = "file.xz"


#my_filters = None

def uniform_trace(id_list, trace_len):
    '''
    Makes a uniform trace using the randomize_trace function, with uniform distro
    :param id_list: id_list: list of ids to sample from
    :param trace_len:
    :return:
    '''
    return randomize_trace(id_list, trace_len, np.ones(len(id_list)))


def randomize_trace(id_list, trace_len, distribution):
    '''
    makes a non-temporal trace from a set of IDs and distribution with lengnth. total number of elements is trace_len*2
    :param id_list: list of ids to sample from
    :param trace_len:
    :param distribution: list of positive values. same len as id_list. This makes a discreet distro for the IDs
    :return:
    '''

    if np.any(distribution < 0):
        raise 'non positive values for distribution are not definite'

    norm_distribution = distribution / np.sum(distribution, dtype=float)
    rng = np.random.default_rng()
    randomized_trace = rng.choice(id_list, trace_len * 2, replace=True, p=norm_distribution)
    return randomized_trace.reshape((trace_len, 2))


def cerat_id_hashed_dict(hash_len, max_elem):
    dict_ids = {}
    for i in range(max_elem):
        h = blake2b(digest_size=hash_len)
        num = bytes(i)
        h.update(num)
        string_hash = h.hexdigest()
        dict_ids[i] = int(string_hash, 16)
    return dict_ids


def hash_row_trace(trace, the_dict):
    new_trace = []
    for i in trace:
        new_trace.append(the_dict[i])
    return new_trace


def hash_trace(trace, the_dict):
    new_trace = []
    for i in trace:
        a, b = i
        new_trace.append([the_dict[a], the_dict[b]])
    return new_trace


def compreess_and_get_byte_size(trace):
    # comp = lzma.LZMACompressor(format=lzma.FORMAT_RAW, filters=my_filters)
    # first_bytes = comp.compress(bytes(trace))
    # rest_bytes = comp.flush()
    # return len(rest_bytes) + len(first_bytes) format=lzma.FORMAT_RAW,
    with lzma.open(compressed_file_name, "w", format=lzma.FORMAT_RAW, filters=my_filters) as f:
        f.write(bytes(trace))
        f.close()
    return os.path.getsize(compressed_file_name)





def calculate_entropy(frequencies):
    # Step 1: Calculate the total frequency
    total_frequency = frequencies / sum(frequencies)

    # Step 2: Calculate probabilities and entropy
    entropy = 0
    for frequency in total_frequency:
        if frequency > 0:
            p_x = frequency
            entropy -= p_x * math.log2(p_x)
    return entropy


def get_trace_complexity(trace, number_of_unique_IDs=None, comp_types="Main"):

    '''
    :param trace: the trace
    :param number_of_unique_IDs:
    :param comp_types: Main gives temporal and non temporal complexity.
    All gives all the types tested in the paper in the resulting dict
    :return: dict with results.
            "temporal":
            "non_temporal":
            "total":
            "entropy":
            \\\\and with 'All'///
            "pair_entropy":
            "src_temporal":
            "src_non_temporal":
            "src_total":
            "dst_temporal":
            "dst_non_temporal":
            "dst_total"
    '''
    assert comp_types == "All" or "Main", "complexity types must be either all or main"
    #trace_len = 2 * len(trace)
    #First we collect some stats from the orginal trace.
    flat_trace = np.array(trace)
    flat_trace = flat_trace.flatten()
    unique_values, counts = np.unique(flat_trace, return_counts=True, axis=0)
    _, counts_pair = np.unique(trace, return_counts=True, axis=0)
    # This can be used to guss the hash length for the trace, but this is not recommended
    if number_of_unique_IDs is None:
        number_of_unique_IDs = len(unique_values)
        print(f"number of unique IDs is: {number_of_unique_IDs}")
    #In the paper the hash lenght was set to be twice this size but seems to be overly cautius
    hash_len = math.ceil(math.log2(number_of_unique_IDs) / 4)  #In Bytes!
    #standtrize the trace
    id_hash_dict = cerat_id_hashed_dict(hash_len, number_of_unique_IDs)
    hashed_trace = hash_trace(trace, id_hash_dict)
    hashed_trace = np.array(hashed_trace)
    ##And take out the sorce and destination coloumns
    if comp_types == "All":
        hashed_trace = hashed_trace.transpose()
        src_trace_row = hashed_trace[0]
        dst_trace_row = hashed_trace[1]
        hashed_trace = hashed_trace.transpose()
    #All traces are prepered

    #Start calcuting the size after compression find natural size
    row_trace = hashed_trace.flatten()
    natural_size = compreess_and_get_byte_size(row_trace)
    if comp_types == "All":
        natural_size_src = compreess_and_get_byte_size(src_trace_row)
        natural_size_dst = compreess_and_get_byte_size(dst_trace_row)
    #row shuffle
    np.random.shuffle(hashed_trace)
    row_trace = hashed_trace.flatten()
    row_shuff_size = compreess_and_get_byte_size(row_trace)
    if comp_types == "All":
        np.random.shuffle(src_trace_row)
        row_shuff_size_src = compreess_and_get_byte_size(src_trace_row)
        np.random.shuffle(dst_trace_row)
        row_shuff_size_dst = compreess_and_get_byte_size(dst_trace_row)

    #Generate a uniform trace.
    unitrace = uniform_trace(list(range(number_of_unique_IDs)), len(trace))
    hashed_trace = hash_trace(unitrace, id_hash_dict)
    hashed_trace = np.array(hashed_trace)
    row_trace = hashed_trace.flatten()
    max_entropy_size = compreess_and_get_byte_size(row_trace)
    if comp_types == "All":
        #both should have the same size as half of the double trace
        src_max_entropy_size = dst_max_entropy_size = max_entropy_size / 2

    #Some entropy calculations
    regular_entropy = calculate_entropy(counts)
    pair_entropy = calculate_entropy(counts_pair)

    #remove the testing file if it exists.
    if os.path.exists(compressed_file_name):
        os.remove(compressed_file_name)

    if comp_types == "All":
        return {
            "temporal": natural_size / row_shuff_size,
            "non_temporal": row_shuff_size / max_entropy_size,
            "total": natural_size / max_entropy_size,
            "entropy": regular_entropy,
            "pair_entropy": pair_entropy,
            "src_temporal": natural_size_src / row_shuff_size_src,
            "src_non_temporal": row_shuff_size_src / src_max_entropy_size,
            "src_total": natural_size_src / src_max_entropy_size,
            "dst_temporal": natural_size_dst / row_shuff_size_dst,
            "dst_non_temporal": row_shuff_size_dst / dst_max_entropy_size,
            "dst_total": natural_size_dst / dst_max_entropy_size,
        }
    else:
        return {
            "temporal": natural_size / row_shuff_size,
            "non_temporal": row_shuff_size / max_entropy_size,
            "total": natural_size / max_entropy_size,
            "entropy": regular_entropy,
            "pair_entropy": pair_entropy
        }
def get_mean_trace_complexity(trace, segment_size, number_of_unique_IDs=None, comp_types="Main"):
    trace_len = len(trace)
    assert trace_len>=segment_size, "trace size must be larger than the trace"
    res_dict = get_trace_complexity(trace[0:segment_size-1], number_of_unique_IDs, comp_types)
    i = segment_size
    num_of_segments_tested = math.floor(trace_len/segment_size)
    while i+segment_size <= trace_len:
        temp_dict = get_trace_complexity(trace[i:i+segment_size-1], number_of_unique_IDs, comp_types)
        res_dict={j: temp_dict[j] + res_dict[j] for j in temp_dict.keys()}
        i+= segment_size
    print(f"A total of {trace_len-i} rows where left out of the calculation due to segment size")
    return {i : res_dict[i] / num_of_segments_tested for i in res_dict}

