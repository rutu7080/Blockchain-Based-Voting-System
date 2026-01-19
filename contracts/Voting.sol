// SPDX-License-Identifier: MIT
pragma solidity ^0.8.28;

contract Voting {
    address public owner;
    
    struct Candidate {
        string name;
        uint256 votes;
    }
    
    struct VoteRecord {
        address voter;
        uint256 candidateIndex;
        uint256 timestamp;
    }
    
    Candidate[] public candidates;
    mapping(address => bool) public hasVoted;  // Track by Ethereum address
    VoteRecord[] public voteRecords;
    
    event CandidateAdded(string name);
    event Voted(address indexed voter, uint256 candidateIndex, uint256 timestamp);
    
    constructor() {
        owner = msg.sender;
    }
    
    modifier onlyOwner() {
        require(msg.sender == owner, "Only owner can perform this action");
        _;
    }
    
    function addCandidate(string memory _name) public onlyOwner {
        candidates.push(Candidate(_name, 0));
        emit CandidateAdded(_name);
    }
    
    // SINGLE ARGUMENT - Matches your Python call
    function vote(uint256 _candidateIndex) public {
        require(!hasVoted[msg.sender], "You have already voted");
        require(_candidateIndex < candidates.length, "Invalid candidate index");
        
        candidates[_candidateIndex].votes++;
        hasVoted[msg.sender] = true;
        
        voteRecords.push(VoteRecord(msg.sender, _candidateIndex, block.timestamp));
        
        emit Voted(msg.sender, _candidateIndex, block.timestamp);
    }
    
    function candidatesCount() public view returns (uint256) {
        return candidates.length;
    }
    
    function getCandidate(uint256 _index) public view returns (string memory, uint256) {
        require(_index < candidates.length, "Invalid candidate index");
        return (candidates[_index].name, candidates[_index].votes);
    }
    
    function hasVotedCheck() public view returns (bool) {
        return hasVoted[msg.sender];
    }
    
    function checkVoterStatus(address _voter) public view returns (bool) {
        return hasVoted[_voter];
    }
    
    function getVoteRecords() public view returns (VoteRecord[] memory) {
        return voteRecords;
    }
}
